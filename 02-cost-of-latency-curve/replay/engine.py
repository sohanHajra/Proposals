"""The 02 replay on one symbol day's events, in plain Python. The rules are in ENGINE.md.

Events are arrays sorted by timestamp (integer microseconds): kind (TRADE or LEVEL), side (for a trade 1 is
a buy taker, for a level 0 is bid and 1 is ask), price in ticks, size, and the snapshot flag for levels.
My orders are never put in the book. Prices inside the engine are tick indices.
"""

import heapq
import json
import math
from pathlib import Path

import numpy as np

from queues import RULES, level_change, needs_draw, trade_at_price

TRADE, LEVEL = 0, 1
T_DEFAULT = 10.0
SPACING_S = 30
ARRIVALS = ("walk", "limit")
TRADERS = ("cross", "zero", "delay", "reprice")
RESENDS = ("keep", "reset")


class Book:
    def __init__(self):
        self.bid, self.ask = {}, {}
        self._bb = self._ba = None
        self.in_snapshot = False

    def set(self, side, px, q, snap):
        if snap and not self.in_snapshot:
            self.bid.clear()
            self.ask.clear()
        self.in_snapshot = snap
        book = self.ask if side else self.bid
        if q > 0:
            book[px] = q
        else:
            book.pop(px, None)
        self._bb = self._ba = None

    def best_bid(self):
        if self._bb is None:
            self._bb = max(self.bid) if self.bid else -1
        return self._bb

    def best_ask(self):
        if self._ba is None:
            self._ba = min(self.ask) if self.ask else -1
        return self._ba

    def ask_size(self, px):
        return self.ask.get(px, 0.0)

    def walk_bids(self, qty, limit=None):
        """Sells qty into the bids, best first, down to limit. The book isn't changed.
        Returns (amount sold, proceeds in ticks, lowest price reached)."""
        sold, cash, low = 0.0, 0.0, None
        for px in sorted(self.bid, reverse=True):
            if limit is not None and px < limit:
                break
            take = min(self.bid[px], qty - sold)
            sold += take
            cash += take * px
            low = px
            if sold >= qty:
                break
        return sold, cash, low


class Setting:
    """resend: the delayed trader's landing at its resting price keeps its place ("keep") or goes to the back
    ("reset"), decided 2026-12-31. dedupe_ms: a drop at the order's price followed within this many ms by a
    buy trade of the same size there counts once (None is off). Both are in the replay README."""

    def __init__(self, trader, delay_ms=0, queue="front", arrival="walk", counting="section3", bid_through=False,
                 resend="keep", dedupe_ms=None):
        if trader not in TRADERS or queue not in RULES or arrival not in ARRIVALS or resend not in RESENDS:
            raise ValueError((trader, queue, arrival, resend))
        if dedupe_ms is not None and (int(dedupe_ms) != dedupe_ms or dedupe_ms <= 0):
            raise ValueError(dedupe_ms)
        self.trader, self.delay_ms, self.queue, self.arrival = trader, delay_ms, queue, arrival
        self.counting, self.bid_through = counting, bid_through
        self.resend, self.dedupe_ms = resend, dedupe_ms
        self.rule = RULES.index(queue)

    def key(self):
        if self.trader == "cross":
            return "cross"
        bt = "/bid_through" if self.bid_through else ""
        dd = f"/dd{self.dedupe_ms}" if self.dedupe_ms else ""
        if self.trader == "zero":
            return f"zero/{self.queue}{bt}{dd}"
        if self.trader == "reprice":
            return f"reprice/{self.delay_ms}ms/{self.queue}{bt}{dd}"
        rs = "/reset" if self.resend == "reset" else ""
        return f"{self.delay_ms}ms/{self.queue}/{self.arrival}/{self.counting}{bt}{rs}{dd}"


def default_settings(delays_ms=(1, 10, 50, 100, 250, 500), queues=RULES, arrivals=ARRIVALS,
                     countings=("section3",), bid_through=False):
    out = [Setting("cross")]
    out += [Setting("zero", queue=q, bid_through=bid_through) for q in queues]
    out += [Setting("delay", d, q, a, c, bid_through) for d in delays_ms for q in queues for a in arrivals
            for c in countings]
    return out


class Run:
    """One setting inside one episode."""

    def __init__(self, s, qty, b0, rng):
        self.s, self.qty, self.b0, self.rng = s, qty, b0, rng
        self.left, self.cash = qty, 0.0
        self.order = None          # [price, A, B]
        self.pending = None        # price decided, not landed yet: a tick index, None for no order, -1 market
        self.done = False
        self.drop = None           # last drop at my price: (time, size, part taken from the queue ahead)
        self.counts = [0, 0, 0, 0]  # same price landings that rest, fills at my price, fills from above, dedupes

    def sell(self, q, px):
        self.left -= q
        self.cash += q * px
        if self.left <= 1e-12 * self.qty:
            self.left = 0.0
            self.done = True
            self.order = None

    def rest(self, px, book):
        self.order = [px, book.ask_size(px), 0.0] if not self.done else None
        self.drop = None

    def cross_now(self, book, limit=None):
        sold, cash, low = book.walk_bids(self.left, limit)
        if sold > 0:
            self.left -= sold
            self.cash += cash
            if self.left <= 1e-12 * self.qty:
                self.left = 0.0
                self.done = True
        return low

    def finish(self, book):
        """The horizon: whatever is left sells into the bids. Returns False if the book has too few."""
        self.order = None
        if not self.done:
            self.cross_now(book)
        if not self.done:
            return False
        return True

    def land(self, book, px):
        """An order at tick px lands. px None pulls the old one; px -1 is a market order."""
        prior = self.order
        same = prior is not None and px is not None and px != -1 and px == prior[0]
        if same and not self.done and self.s.resend == "keep":
            bb = book.best_bid()
            if not (bb >= 0 and px <= bb):
                self.counts[0] += 1
                return
        self.order = None
        if self.done or px is None:
            return
        if px == -1:
            self.cross_now(book)
            return
        bb = book.best_bid()
        if bb >= 0 and px <= bb:
            if self.s.arrival == "limit":
                self.sell(self.left, px)
                return
            self.cross_now(book, px)
        if not self.done:
            self.rest(px, book)
            if same:
                self.counts[0] += 1

    def on_trade(self, buy, px, q, t=0):
        if self.done or self.order is None or not buy:
            return
        p, A, B = self.order
        if px > p:
            self.counts[2] += 1
            self.sell(self.left, p)
        elif px == p:
            if self.s.dedupe_ms and self.drop is not None:
                td, dq, taken = self.drop
                if 0 < t - td <= self.s.dedupe_ms * 1000 and abs(q - dq) <= 1e-9 * max(1.0, dq):
                    q = max(0.0, q - taken)
                    self.drop = None
                    self.counts[3] += 1
            A, f = trade_at_price(A, q, self.left)
            self.order[1] = A
            if f > 0:
                self.counts[1] += 1
                self.sell(f, p)

    def on_book(self, book, t=0):
        if self.done or self.order is None:
            return
        p, A, B = self.order
        if self.s.bid_through and book.best_bid() >= p:
            self.sell(self.left, p)
            return
        qobs = book.ask_size(p)
        if qobs != A + B:
            u = self.rng.random() if needs_draw(A, B, qobs, self.s.rule) else 0.0
            nA, nB = level_change(A, B, qobs, self.s.rule, u)
            if self.s.dedupe_ms and qobs < A + B:
                self.drop = (t, A + B - qobs, A - nA)
            self.order[1], self.order[2] = nA, nB

    def value(self, tick):
        if not self.done:
            return math.nan
        return (self.cash / self.qty - self.b0) * tick


def premium_ticks(u, tick):
    """Premium in price units to ticks, rounded down; None for +inf (no order), -1 market for -inf."""
    if u == math.inf:
        return None
    if u == -math.inf:
        return "market"
    return math.floor(u / tick + 1e-9)


def run_day(ev, day0, tick, delta, premia, settings, qty=1.0, T=T_DEFAULT, spacing_s=SPACING_S,
            episodes=None, seed=(20261128,)):
    """Every episode of one symbol day under every setting.

    ev: dict of arrays ts, kind, side, px, q, snap. premia: (delay_ms, counting) -> premia in price units,
    decision i using premia[i] and a market order after the last one. episodes: start times in us, by
    default every spacing_s from day0 through the day. Returns values in price units per setting key."""
    T_us = int(round(T * 1e6))
    if episodes is None:
        episodes = [day0 + k * spacing_s * 1_000_000 for k in range(86400 // spacing_s)]
    dticks = math.floor(delta / tick + 1e-9)
    keys = [s.key() for s in settings]
    rngs = [np.random.default_rng(np.random.SeedSequence(list(seed) + [i])) for i in range(len(settings))]
    vals = {k: [] for k in keys}
    counts = {k: [0, 0, 0, 0] for k in keys}
    skipped, short_book, no_bid = 0, 0, 0

    acts = []                    # (time, order, kind, data)
    seq = 0
    for t0 in episodes:
        acts.append((t0, seq, "start", t0))
        seq += 1
    heapq.heapify(acts)

    book = Book()
    live = []                    # Run objects of the episode in progress
    ts, kind, side, px, q, snap = (ev[k] for k in ("ts", "kind", "side", "px", "q", "snap"))
    n = len(ts)
    i = 0

    def push(t, what, data):
        nonlocal seq
        heapq.heappush(acts, (t, seq, what, data))
        seq += 1

    def do(t, what, data):
        nonlocal live, skipped, short_book, no_bid
        if what == "start":
            bb, ba = book.best_bid(), book.best_ask()
            if bb < 0 or ba < 0 or bb >= ba:
                skipped += 1
                for k in keys:
                    vals[k].append(math.nan)
                return
            live = [Run(s, qty, bb, rngs[j]) for j, s in enumerate(settings)]
            for j, r in enumerate(live):
                tr = r.s.trader
                if tr == "cross":
                    r.cross_now(book)
                elif tr == "zero":
                    r.rest(bb + dticks, book)
                    push(t + T_us, "end", j)
                elif tr == "reprice":
                    r.rest(bb + dticks, book)
                    dt = r.s.delay_ms * 1000
                    for k in range(1, (T_us - 1) // dt + 1):
                        push(t + k * dt, "reprice", j)
                    push(t + T_us, "end", j)
                else:
                    dt = r.s.delay_ms * 1000
                    u = premia[(r.s.delay_ms, r.s.counting)]
                    for k in range(len(u) + 2):
                        push(t + k * dt, "tick", (j, k, len(u)))
            push(t + T_us + max([s.delay_ms for s in settings] + [0]) * 1000 + 1, "close", None)
        elif what == "tick":
            j, k, m = data
            r = live[j]
            if k >= 1:
                landing = r.pending
                if landing == "market":
                    landing = -1
                r.land(book, landing)
                if k == m + 1:
                    if not r.finish(book):
                        short_book += 1
                    return
            if k <= m:
                if k == m:
                    r.pending = "market"
                else:
                    bb = book.best_bid()
                    if bb < 0:
                        no_bid += 1
                        r.pending = None
                    else:
                        u = premia[(r.s.delay_ms, r.s.counting)][k]
                        pt = premium_ticks(u, tick)
                        r.pending = pt if pt in (None, "market") else bb + pt
        elif what == "reprice":
            r = live[data]
            bb = book.best_bid()
            if not r.done and r.order is not None and bb >= 0 and bb + dticks != r.order[0]:
                r.rest(bb + dticks, book)
        elif what == "end":
            if not live[data].finish(book):
                short_book += 1
        elif what == "close":
            for k, r in zip(keys, live):
                vals[k].append(r.value(tick))
                counts[k] = [a + b for a, b in zip(counts[k], r.counts)]
            live = []

    while i < n or acts:
        t_next = ts[i] if i < n else None
        while acts and (t_next is None or acts[0][0] < t_next):
            t, _, what, data = heapq.heappop(acts)
            do(t, what, data)
        if t_next is None:
            break
        j = i
        while j < n and ts[j] == t_next:
            j += 1
        changed = False
        for e in range(i, j):
            if kind[e] == TRADE:
                for r in live:
                    r.on_trade(bool(side[e]), int(px[e]), float(q[e]), int(t_next))
        for e in range(i, j):
            if kind[e] == LEVEL:
                book.set(int(side[e]), int(px[e]), float(q[e]), bool(snap[e]))
                changed = True
        if changed:
            for r in live:
                if r.s.trader == "zero" and not r.done and r.order is not None:
                    p = book.best_bid() + dticks
                    if book.best_bid() >= 0 and p != r.order[0]:
                        r.rest(p, book)
                        continue
                r.on_book(book, int(t_next))
        i = j

    return {"values": {k: v for k, v in vals.items()}, "episodes": len(episodes), "skipped": skipped,
            "short_book": short_book, "no_bid_at_decision": no_bid, "counts": counts}


def lc(values, delay_key, zero_key, cross_key="cross"):
    """Measured LC over the episodes where all three traders have a value."""
    v0, vd, vc = (np.asarray(values[k], float) for k in (zero_key, delay_key, cross_key))
    ok = ~(np.isnan(v0) | np.isnan(vd) | np.isnan(vc))
    a, b, c = v0[ok].mean(), vd[ok].mean(), vc[ok].mean()
    return (a - b) / (a - c)


def replay(out, ev, day0, tick, delta, premia, settings, meta, **kw):
    """run_day written to out. Refuses before doing anything if out exists."""
    out = Path(out)
    if out.exists():
        raise FileExistsError(f"{out} exists; not running")
    res = run_day(ev, day0, tick, delta, premia, settings, **kw)
    write_results(out, res, meta)
    return res


def write_results(out, res, meta):
    out = Path(out)
    if out.exists():
        raise FileExistsError(f"{out} exists; not writing over it")
    out.parent.mkdir(parents=True, exist_ok=True)
    clean = {k: [None if (isinstance(x, float) and math.isnan(x)) else x for x in v]
             for k, v in res["values"].items()}
    out.write_text(json.dumps({**meta, **{k: v for k, v in res.items() if k != "values"}, "values": clean}))
