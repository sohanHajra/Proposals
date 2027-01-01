"""engine.py compiled with numba, for whole days. Same rules and the same order of events within a timestamp,
so it has to give the same values; tests/test_fast_engine.py checks it against engine.py.

The book is a dense array per side over [lo, lo + size), as in book.py, so levels outside it are dropped
and counted. engine.py keeps every level. Events are fed in chunks that never split a timestamp.
"""

import math

import numpy as np
from numba import njit

import queues
from engine import LEVEL, SPACING_S, T_DEFAULT, TRADE, premium_ticks

_level_change = njit(cache=True)(queues.level_change)
_needs_draw = njit(cache=True)(queues.needs_draw)

INF = np.iinfo(np.int64).max
CROSS, ZERO, DELAY, REPRICE = 0, 1, 2, 3
P_NONE, P_MARKET, P_PRICE = 0, 1, 2
U_BUF = 4096
# g: episode now, next episode, close time, skipped, short book, no bid, in snapshot, best bid, best ask,
# dropped, t0, lowest and highest slot touched since the last clear, levels shown on each side
G_CUR, G_NEXT, G_CLOSE, G_SKIP, G_SHORT, G_NOBID, G_SNAP, G_BB, G_BA, G_DROP, G_T0, G_LO, G_HI, G_NB, G_NA = range(15)
N_G = 15
# counters per setting: same price landings that rest, fills at the order's price, fills from above, dedupes
N_C = 4


@njit(cache=True)
def _walk(bid, g, lo, qty, has_limit, limit):
    sold, cash = 0.0, 0.0
    j = g[G_BB]
    while j >= 0:
        if bid[j] > 0.0:
            p = j + lo
            if has_limit and p < limit:
                break
            take = min(bid[j], qty - sold)
            sold += take
            cash += take * p
            if sold >= qty:
                break
        j -= 1
    return sold, cash


@njit(cache=True)
def _best_bid(g, lo):
    return g[G_BB] + lo if g[G_BB] >= 0 else -1


@njit(cache=True)
def _ask_size(ask, lo, p):
    j = p - lo
    if j < 0 or j >= ask.shape[0]:
        return 0.0
    return ask[j]


@njit(cache=True)
def _cross_now(s, bid, g, lo, qty, left, cash, done, has_limit, limit):
    sold, c = _walk(bid, g, lo, left[s], has_limit, limit)
    if sold > 0:
        left[s] -= sold
        cash[s] += c
        if left[s] <= 1e-12 * qty:
            left[s] = 0.0
            done[s] = 1


@njit(cache=True)
def _sell(s, q, p, qty, left, cash, done, has):
    left[s] -= q
    cash[s] += q * p
    if left[s] <= 1e-12 * qty:
        left[s] = 0.0
        done[s] = 1
        has[s] = 0


@njit(cache=True)
def _rest(s, p, ask, lo, done, has, opx, oA, oB):
    if done[s]:
        has[s] = 0
    else:
        has[s] = 1
        opx[s] = p
        oA[s] = _ask_size(ask, lo, p)
        oB[s] = 0.0


@njit(cache=True)
def _set_level(bid, ask, g, sd, j, q, snap):
    size = bid.shape[0]
    if snap and g[G_SNAP] == 0:
        if g[G_HI] >= g[G_LO]:
            bid[g[G_LO]:g[G_HI] + 1] = 0.0
            ask[g[G_LO]:g[G_HI] + 1] = 0.0
        g[G_LO], g[G_HI] = size, -1
        g[G_BB], g[G_BA] = -1, -1
        g[G_NB], g[G_NA] = 0, 0
    g[G_SNAP] = 1 if snap else 0
    if j < 0 or j >= size:
        g[G_DROP] += 1
        return
    v = q if q > 0.0 else 0.0
    if j < g[G_LO]:
        g[G_LO] = j
    if j > g[G_HI]:
        g[G_HI] = j
    if sd == 0:
        g[G_NB] += (v > 0.0) - (bid[j] > 0.0)
        bid[j] = v
        if v > 0.0:
            if j > g[G_BB]:
                g[G_BB] = j
        elif g[G_NB] == 0:
            g[G_BB] = -1
        elif j == g[G_BB]:
            b = j - 1
            while b >= 0 and bid[b] <= 0.0:
                b -= 1
            g[G_BB] = b
    else:
        g[G_NA] += (v > 0.0) - (ask[j] > 0.0)
        ask[j] = v
        if v > 0.0:
            if g[G_BA] < 0 or j < g[G_BA]:
                g[G_BA] = j
        elif g[G_NA] == 0:
            g[G_BA] = -1
        elif j == g[G_BA]:
            a = j + 1
            while a < size and ask[a] <= 0.0:
                a += 1
            g[G_BA] = a if a < size else -1


@njit(cache=True)
def run_chunk(ts, kind, side, px, q, snap, i0, final,
              bid, ask, lo, g, eps, vals,
              trader, dly, rule, arr, bt, m, ptk, pkd,
              qty, tick, dticks, T_us, close_off,
              left, cash, done, has, opx, oA, oB, pk, ppx, b0, nxt, kk,
              U, upos, uend, keep, ddw, dT, dQ, dR, cnt):
    """Runs events from i0 on. Returns (index reached, 1 when a uniform buffer needs refilling first)."""
    n = ts.shape[0]
    ns = trader.shape[0]
    i = i0
    while True:
        tlim = ts[i] if i < n else INF
        if i >= n and not final:
            return i, 0
        # actions before tlim, in time order; runs don't touch each other or the book
        while True:
            if g[G_CUR] >= 0:
                for s in range(ns):
                    while nxt[s] < tlim:
                        t0 = g[G_T0]
                        if trader[s] == REPRICE and nxt[s] - t0 < T_us:
                            if not done[s] and has[s]:
                                bb = _best_bid(g, lo)
                                if bb >= 0 and bb + dticks != opx[s]:
                                    _rest(s, bb + dticks, ask, lo, done, has, opx, oA, oB)
                                    dT[s] = -1
                            kk[s] += 1
                            nxt[s] = min(t0 + kk[s] * dly[s], t0 + T_us)
                            continue
                        if trader[s] == ZERO or trader[s] == REPRICE:
                            nxt[s] = INF
                            has[s] = 0
                            if not done[s]:
                                _cross_now(s, bid, g, lo, qty, left, cash, done, False, 0)
                            if not done[s]:
                                g[G_SHORT] += 1
                            continue
                        k = kk[s]
                        if k >= 1:
                            # land the pending order
                            prior, prior_px = has[s], opx[s]
                            same = prior == 1 and pk[s] == P_PRICE and ppx[s] != -1 and ppx[s] == prior_px
                            kept = False
                            if same and done[s] == 0 and keep[s] == 1:
                                bb = _best_bid(g, lo)
                                if not (bb >= 0 and ppx[s] <= bb):
                                    kept = True
                                    cnt[s, 0] += 1
                            if not kept:
                                has[s] = 0
                            if not kept and done[s] == 0 and pk[s] != P_NONE:
                                if pk[s] == P_MARKET or ppx[s] == -1:
                                    _cross_now(s, bid, g, lo, qty, left, cash, done, False, 0)
                                else:
                                    p = ppx[s]
                                    bb = _best_bid(g, lo)
                                    lim_sold = False
                                    if bb >= 0 and p <= bb:
                                        if arr[s] == 1:
                                            _sell(s, left[s], p, qty, left, cash, done, has)
                                            lim_sold = True
                                        else:
                                            _cross_now(s, bid, g, lo, qty, left, cash, done, True, p)
                                    if not lim_sold and done[s] == 0:
                                        _rest(s, p, ask, lo, done, has, opx, oA, oB)
                                        dT[s] = -1
                                        if same:
                                            cnt[s, 0] += 1
                            if k == m[s] + 1:
                                has[s] = 0
                                if not done[s]:
                                    _cross_now(s, bid, g, lo, qty, left, cash, done, False, 0)
                                if not done[s]:
                                    g[G_SHORT] += 1
                                nxt[s] = INF
                                continue
                        if k <= m[s]:
                            if k == m[s]:
                                pk[s] = P_MARKET
                            else:
                                bb = _best_bid(g, lo)
                                if bb < 0:
                                    g[G_NOBID] += 1
                                    pk[s] = P_NONE
                                else:
                                    pk[s] = pkd[s, k]
                                    if pk[s] == P_PRICE:
                                        ppx[s] = bb + ptk[s, k]
                        kk[s] = k + 1
                        nxt[s] = t0 + (k + 1) * dly[s]
                if g[G_CLOSE] < tlim:
                    e = g[G_CUR]
                    for s in range(ns):
                        vals[s, e] = (cash[s] / qty - b0[s]) * tick if done[s] else np.nan
                    g[G_CUR] = -1
                    continue
                break
            else:
                e = g[G_NEXT]
                if e < eps.shape[0] and eps[e] < tlim:
                    g[G_NEXT] = e + 1
                    t0 = eps[e]
                    bb = _best_bid(g, lo)
                    ba = g[G_BA] + lo if g[G_BA] >= 0 else -1
                    if bb < 0 or ba < 0 or bb >= ba:
                        g[G_SKIP] += 1
                        continue
                    g[G_CUR] = e
                    g[G_T0] = t0
                    g[G_CLOSE] = t0 + close_off
                    for s in range(ns):
                        left[s] = qty
                        cash[s] = 0.0
                        done[s] = 0
                        has[s] = 0
                        pk[s] = P_NONE
                        b0[s] = bb
                        nxt[s] = INF
                        kk[s] = 0
                    for s in range(ns):
                        if trader[s] == CROSS:
                            _cross_now(s, bid, g, lo, qty, left, cash, done, False, 0)
                        elif trader[s] == ZERO:
                            _rest(s, bb + dticks, ask, lo, done, has, opx, oA, oB)
                            dT[s] = -1
                            nxt[s] = t0 + T_us
                        elif trader[s] == REPRICE:
                            _rest(s, bb + dticks, ask, lo, done, has, opx, oA, oB)
                            dT[s] = -1
                            kk[s] = 1
                            nxt[s] = min(t0 + dly[s], t0 + T_us)
                        else:
                            nxt[s] = t0
                    continue
                break
        if i >= n:
            return i, 0
        for s in range(ns):
            if rule[s] == 1 and upos[s] >= uend[s]:
                return i, 1
        j = i
        while j < n and ts[j] == ts[i]:
            j += 1
        live = g[G_CUR] >= 0
        if live:
            for e in range(i, j):
                if kind[e] == 0 and side[e] == 1:
                    p = px[e]
                    for s in range(ns):
                        if done[s] or not has[s]:
                            continue
                        op = opx[s]
                        if p > op:
                            cnt[s, 2] += 1
                            _sell(s, left[s], op, qty, left, cash, done, has)
                        elif p == op:
                            qe = q[e]
                            if ddw[s] > 0 and dT[s] >= 0:
                                dq = dQ[s]
                                if 0 < ts[i] - dT[s] <= ddw[s] and abs(qe - dq) <= 1e-9 * max(1.0, dq):
                                    qe = max(0.0, qe - dR[s])
                                    dT[s] = -1
                                    cnt[s, 3] += 1
                            take = min(oA[s], qe)
                            oA[s] = oA[s] - take
                            f = min(qe - take, left[s])
                            if f > 0:
                                cnt[s, 1] += 1
                                _sell(s, f, op, qty, left, cash, done, has)
        changed = False
        for e in range(i, j):
            if kind[e] == 1:
                _set_level(bid, ask, g, side[e], px[e] - lo, q[e], snap[e])
                changed = True
        if changed and live:
            bbp = _best_bid(g, lo)
            for s in range(ns):
                if done[s] or not has[s]:
                    continue
                if trader[s] == ZERO:
                    p = bbp + dticks
                    if bbp >= 0 and p != opx[s]:
                        _rest(s, p, ask, lo, done, has, opx, oA, oB)
                        dT[s] = -1
                        continue
                op = opx[s]
                if bt[s] and bbp >= op:
                    _sell(s, left[s], op, qty, left, cash, done, has)
                    continue
                qobs = _ask_size(ask, lo, op)
                A, B = oA[s], oB[s]
                if qobs != A + B:
                    u = 0.0
                    if _needs_draw(A, B, qobs, rule[s]):
                        u = U[s, upos[s]]
                        upos[s] += 1
                    nA, nB = _level_change(A, B, qobs, rule[s], u)
                    if ddw[s] > 0 and qobs < A + B:
                        dT[s], dQ[s], dR[s] = ts[i], A + B - qobs, A - nA
                    oA[s], oB[s] = nA, nB
        i = j


class FastRun:
    """One symbol day (or one batch of simulated episodes) under a list of engine.Setting, fed in chunks."""

    def __init__(self, settings, premia, tick, delta, episodes, lo, size, qty=1.0, T=T_DEFAULT,
                 seed=(20261128,)):
        ns = len(settings)
        self.settings, self.keys = settings, [s.key() for s in settings]
        self.tick, self.qty = float(tick), float(qty)
        self.dticks = math.floor(delta / tick + 1e-9)
        self.T_us = int(round(T * 1e6))
        self.close_off = self.T_us + max([s.delay_ms for s in settings] + [0]) * 1000 + 1
        self.eps = np.asarray(episodes, np.int64)
        if np.any(np.diff(self.eps) <= self.close_off):
            raise ValueError("episodes overlap")
        self.lo = int(lo)
        self.bid, self.ask = np.zeros(int(size)), np.zeros(int(size))
        self.g = np.zeros(N_G, np.int64)
        self.g[[G_CUR, G_BB, G_BA, G_HI]] = -1
        self.g[G_LO] = int(size)
        self.vals = np.full((ns, len(self.eps)), np.nan)
        code = {"cross": CROSS, "zero": ZERO, "delay": DELAY, "reprice": REPRICE}
        self.trader = np.array([code[s.trader] for s in settings], np.int8)
        self.dly = np.array([s.delay_ms * 1000 for s in settings], np.int64)
        self.rule = np.array([s.rule for s in settings], np.int8)
        self.arr = np.array([1 if s.arrival == "limit" else 0 for s in settings], np.int8)
        self.bt = np.array([1 if s.bid_through else 0 for s in settings], np.int8)
        us = [premia[(s.delay_ms, s.counting)] if s.trader == "delay" else np.zeros(0) for s in settings]
        self.m = np.array([len(u) for u in us], np.int64)
        w = max(1, int(self.m.max()) + 1)
        self.ptk = np.zeros((ns, w), np.int64)
        self.pkd = np.zeros((ns, w), np.int8)
        for s, u in enumerate(us):
            for k, x in enumerate(u):
                pt = premium_ticks(x, tick)
                if pt is None:
                    self.pkd[s, k] = P_NONE
                elif pt == "market":
                    self.pkd[s, k] = P_MARKET
                else:
                    self.pkd[s, k], self.ptk[s, k] = P_PRICE, pt
        self.left, self.cash = np.zeros(ns), np.zeros(ns)
        self.done, self.has, self.pk = (np.zeros(ns, np.int8) for _ in range(3))
        self.oA, self.oB = np.zeros(ns), np.zeros(ns)
        self.opx, self.ppx, self.b0, self.kk = (np.zeros(ns, np.int64) for _ in range(4))
        self.nxt = np.full(ns, INF, np.int64)
        self.keep = np.array([1 if s.trader == "delay" and s.resend == "keep" else 0 for s in settings], np.int8)
        self.ddw = np.array([int(s.dedupe_ms) * 1000 if s.dedupe_ms else 0 for s in settings], np.int64)
        self.dT = np.full(ns, -1, np.int64)
        self.dQ, self.dR = np.zeros(ns), np.zeros(ns)
        self.cnt = np.zeros((ns, N_C), np.int64)
        self.rngs = [np.random.default_rng(np.random.SeedSequence(list(seed) + [i])) for i in range(ns)]
        self.U = np.zeros((ns, U_BUF))
        self.upos = np.zeros(ns, np.int64)
        self.uend = np.zeros(ns, np.int64)
        self._refill()

    def _refill(self):
        for s in range(len(self.settings)):
            if self.rule[s] != 1 or self.upos[s] < self.uend[s]:
                continue
            self.U[s] = self.rngs[s].random(U_BUF)
            self.upos[s], self.uend[s] = 0, U_BUF

    def feed(self, ev, final=False):
        """ev: dict of arrays as engine.run_day takes. Must not split a timestamp with the next feed."""
        a = [np.ascontiguousarray(ev[k], t) for k, t in (("ts", np.int64), ("kind", np.int8), ("side", np.int8),
                                                       ("px", np.int64), ("q", np.float64), ("snap", np.bool_))]
        i = 0
        while True:
            i, need = run_chunk(*a, i, final, self.bid, self.ask, self.lo, self.g, self.eps, self.vals,
                                self.trader, self.dly, self.rule, self.arr, self.bt, self.m, self.ptk, self.pkd,
                                self.qty, self.tick, self.dticks, self.T_us, self.close_off,
                                self.left, self.cash, self.done, self.has, self.opx, self.oA, self.oB,
                                self.pk, self.ppx, self.b0, self.nxt, self.kk, self.U, self.upos, self.uend,
                                self.keep, self.ddw, self.dT, self.dQ, self.dR, self.cnt)
            if not need:
                return
            self._refill()

    def result(self):
        g = self.g
        return {"values": {k: list(self.vals[s]) for s, k in enumerate(self.keys)}, "episodes": len(self.eps),
                "skipped": int(g[G_SKIP]), "short_book": int(g[G_SHORT]), "no_bid_at_decision": int(g[G_NOBID]),
                "dropped": int(g[G_DROP]),
                "counts": {k: [int(x) for x in self.cnt[s]] for s, k in enumerate(self.keys)}}


def run_day(ev, day0, tick, delta, premia, settings, qty=1.0, T=T_DEFAULT, spacing_s=SPACING_S, episodes=None,
            seed=(20261128,), lo=None, size=None):
    """Same call as engine.run_day on events held whole. The book array spans lo..lo+size, by default
    the first price over 5 to 5 times it."""
    if episodes is None:
        episodes = [day0 + k * spacing_s * 1_000_000 for k in range(86400 // spacing_s)]
    if lo is None:
        lo, size = bounds(ev["px"][ev["kind"] == LEVEL])
    r = FastRun(settings, premia, tick, delta, episodes, lo, size, qty, T, seed)
    r.feed(ev, final=True)
    return r.result()


def bounds(pidx):
    """Array bounds from the median level price of the first chunk, as book.py's users set them."""
    p0 = float(np.median(pidx))
    lo = int(p0 / 5.0)
    return lo, int(5.0 * p0) - lo + 1


def merge(l2, trades):
    """One feed from level rows (ts, snap, side, pidx, amt) and trade rows (ts, pidx, buy, amt): stable by
    time, level rows keep their file order."""
    lt, ls, lside, lp, la = l2
    tt, tp, tb, ta = trades
    ts = np.concatenate([lt, tt])
    o = np.argsort(ts, kind="stable")
    return {"ts": ts[o],
            "kind": np.concatenate([np.full(len(lt), LEVEL, np.int8), np.full(len(tt), TRADE, np.int8)])[o],
            "side": np.concatenate([lside.astype(np.int8), tb.astype(np.int8)])[o],
            "px": np.concatenate([lp, tp]).astype(np.int64)[o],
            "q": np.concatenate([la, ta]).astype(np.float64)[o],
            "snap": np.concatenate([ls.astype(bool), np.zeros(len(tt), bool)])[o]}


def stream(l2_chunks, trades, tick, t_end=None):
    """Feeds for a day from tardis.l2_chunks and trade arrays (local ts, price, buy, amount), holding back the
    last timestamp of each chunk so no feed splits one. Prices become tick indices. Yields
    (feed, is_last, first chunk's level prices)."""
    import tardis
    tt, tpx, tb, ta = trades
    tpi, _ = tardis.ticks(tpx, tick)
    carry = None
    first = None
    tpos = 0
    for ts, snap, side, price, amt in l2_chunks:
        pidx, _ = tardis.ticks(price, tick)
        if first is None:
            first = pidx
        rows = (ts, snap, side, pidx, amt)
        if carry is not None:
            rows = tuple(np.concatenate([c, r]) for c, r in zip(carry, rows))
        cut = rows[0][-1]
        keep = rows[0] < cut
        carry = tuple(r[~keep] for r in rows)
        rows = tuple(r[keep] for r in rows)
        tend = np.searchsorted(tt, cut, side="left")
        yield merge(rows, (tt[tpos:tend], tpi[tpos:tend], tb[tpos:tend], ta[tpos:tend])), False, first
        tpos = tend
    yield merge(carry, (tt[tpos:], tpi[tpos:], tb[tpos:], ta[tpos:])), True, first
