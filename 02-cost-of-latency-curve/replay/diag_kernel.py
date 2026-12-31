"""fast_engine.run_chunk with counters, for the 1 ms diagnostic in STRESS_TESTS.md (2026-12-30).

Only the zero latency trader and the delayed trader under front, walk the book, trades only fills. The
rules are fast_engine's, line for line; what's added only reads state and writes counters, and diag_1ms.py
checks the values against the stored replay values before using any count.
"""

import numpy as np
from numba import njit

from fast_engine import (G_BA, G_BB, G_CLOSE, G_CUR, G_NEXT, G_SHORT, G_SKIP, G_SNAP, G_T0, INF, P_MARKET,
                         P_NONE, P_PRICE, ZERO, _ask_size, _best_bid, _cross_now, _level_change, _rest,
                         _set_level, _walk)

# counters, one row per setting
C_LAND, C_LAND_MKT, C_ARR_QTY, C_ARR_VS_B0, C_LAND_REST, C_SAME_PX, C_SAME_PX_DA, C_NEW_PX, C_NO_PRIOR, \
    C_ZT_LAND, C_ZT_LAND_MKT, C_MKT_LAND, C_REST_SNAP, C_DEC_SNAP, C_Z_KEEP, C_Z_REPRICE, C_HOR_QTY, \
    C_LAST_MIN, C_LAST_MAX, C_AT_PX_QTY, C_THRU_QTY, C_EPIS, C_DEC, C_DEC_BELOW, C_ARR_PX_VS_P, C_EP_ARR = range(26)
N_C = 26
# fill records
F_TS, F_S, F_KIND, F_Q, F_P, F_A_BEFORE, F_A_REST, F_AGE, F_BB, F_BA, F_QOBS, F_POST_BA, F_POST_Q, F_EP, F_B0, \
    F_TQ = range(16)
N_F = 16


@njit(cache=True)
def _rest_d(s, p, ask, lo, done, has, opx, oA, oB, t, rest_ts, rest_A, C, g):
    _rest(s, p, ask, lo, done, has, opx, oA, oB)
    if has[s]:
        rest_ts[s] = t
        rest_A[s] = oA[s]
        if g[G_SNAP] == 1:
            C[s, C_REST_SNAP] += 1


@njit(cache=True)
def _fill_rec(F, nf, t, s, kind, f, p, A_before, rest_A, rest_ts, bb, ba, qobs, e, b0, tq):
    r = nf[0]
    if r < F.shape[0]:
        F[r, F_TS] = t
        F[r, F_S] = s
        F[r, F_KIND] = kind
        F[r, F_Q] = f
        F[r, F_P] = p
        F[r, F_A_BEFORE] = A_before
        F[r, F_A_REST] = rest_A
        F[r, F_AGE] = t - rest_ts
        F[r, F_BB] = bb
        F[r, F_BA] = ba
        F[r, F_QOBS] = qobs
        F[r, F_EP] = e
        F[r, F_B0] = b0
        F[r, F_TQ] = tq
    nf[0] = r + 1


@njit(cache=True)
def run_chunk_diag(ts, kind, side, px, q, snap, i0, final,
                   bid, ask, lo, g, eps, vals,
                   trader, dly, m, ptk, pkd,
                   qty, tick, dticks, T_us, close_off,
                   left, cash, done, has, opx, oA, oB, pk, ppx, b0, nxt, kk,
                   rest_ts, rest_A, pz, C, F, nf, TM, ntm, last_touch, SN, nsn):
    n = ts.shape[0]
    ns = trader.shape[0]
    ntm[0] = 0
    i = i0
    while True:
        tlim = ts[i] if i < n else INF
        if i >= n and not final:
            return i
        while True:
            if g[G_CUR] >= 0:
                for s in range(ns):
                    while nxt[s] < tlim:
                        t0 = g[G_T0]
                        if trader[s] == ZERO:
                            nxt[s] = INF
                            has[s] = 0
                            if not done[s]:
                                l0 = left[s]
                                _cross_now(s, bid, g, lo, qty, left, cash, done, False, 0)
                                C[s, C_HOR_QTY] += l0 - left[s]
                            if not done[s]:
                                g[G_SHORT] += 1
                            continue
                        k = kk[s]
                        tnow = nxt[s]
                        if k >= 1:
                            prior_has, prior_px, prior_A = has[s], opx[s], oA[s]
                            has[s] = 0
                            if done[s] == 0 and pk[s] != P_NONE:
                                if pk[s] == P_MARKET or ppx[s] == -1:
                                    C[s, C_MKT_LAND] += 1
                                    if k == m[s] + 1:
                                        off = tnow - t0
                                        if C[s, C_LAST_MIN] < 0 or off < C[s, C_LAST_MIN]:
                                            C[s, C_LAST_MIN] = off
                                        if off > C[s, C_LAST_MAX]:
                                            C[s, C_LAST_MAX] = off
                                    l0 = left[s]
                                    _cross_now(s, bid, g, lo, qty, left, cash, done, False, 0)
                                    C[s, C_HOR_QTY] += l0 - left[s]
                                else:
                                    p = ppx[s]
                                    bb = _best_bid(g, lo)
                                    C[s, C_LAND] += 1
                                    if bb >= 0 and p <= bb:
                                        C[s, C_LAND_MKT] += 1
                                        if pz[s] == 0:
                                            C[s, C_ZT_LAND_MKT] += 1
                                        l0, c0 = left[s], cash[s]
                                        _cross_now(s, bid, g, lo, qty, left, cash, done, True, p)
                                        sold = l0 - left[s]
                                        if sold > 0:
                                            C[s, C_ARR_QTY] += sold
                                            C[s, C_ARR_VS_B0] += (cash[s] - c0) - sold * b0[s]
                                            C[s, C_ARR_PX_VS_P] += (cash[s] - c0) - sold * p
                                    if done[s] == 0:
                                        _rest_d(s, p, ask, lo, done, has, opx, oA, oB, tnow, rest_ts, rest_A, C, g)
                                        C[s, C_LAND_REST] += 1
                                        if prior_has == 1 and prior_px == p:
                                            C[s, C_SAME_PX] += 1
                                            C[s, C_SAME_PX_DA] += oA[s] - prior_A
                                        elif prior_has == 1:
                                            C[s, C_NEW_PX] += 1
                                        else:
                                            C[s, C_NO_PRIOR] += 1
                            if k == m[s] + 1:
                                has[s] = 0
                                if not done[s]:
                                    l0 = left[s]
                                    _cross_now(s, bid, g, lo, qty, left, cash, done, False, 0)
                                    C[s, C_HOR_QTY] += l0 - left[s]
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
                                    pk[s] = P_NONE
                                else:
                                    pk[s] = pkd[s, k]
                                    if pk[s] == P_PRICE:
                                        ppx[s] = bb + ptk[s, k]
                                        C[s, C_DEC] += 1
                                        if ptk[s, k] < dticks:
                                            C[s, C_DEC_BELOW] += 1
                                        pz[s] = ptk[s, k]
                                        if ptk[s, k] == 0:
                                            C[s, C_ZT_LAND] += 1
                                        if g[G_SNAP] == 1:
                                            C[s, C_DEC_SNAP] += 1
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
                        C[s, C_EPIS] += 1
                    for s in range(ns):
                        if trader[s] == ZERO:
                            _rest_d(s, bb + dticks, ask, lo, done, has, opx, oA, oB, t0, rest_ts, rest_A, C, g)
                            nxt[s] = t0 + T_us
                        else:
                            nxt[s] = t0
                    continue
                break
        if i >= n:
            return i
        j = i
        while j < n and ts[j] == ts[i]:
            j += 1
        live = g[G_CUR] >= 0
        f0 = nf[0]
        if live:
            for e in range(i, j):
                if kind[e] == 0 and side[e] == 1:
                    p = px[e]
                    for s in range(ns):
                        if done[s] or not has[s]:
                            continue
                        op = opx[s]
                        bb, ba = _best_bid(g, lo), (g[G_BA] + lo if g[G_BA] >= 0 else -1)
                        if p > op:
                            f = left[s]
                            _fill_rec(F, nf, ts[i], s, 1, f, op, -1.0, rest_A[s], rest_ts[s], bb, ba,
                                      _ask_size(ask, lo, op), g[G_CUR], b0[s], q[e])
                            C[s, C_THRU_QTY] += f
                            left[s] -= f
                            cash[s] += f * op
                            if left[s] <= 1e-12 * qty:
                                left[s] = 0.0
                                done[s] = 1
                                has[s] = 0
                        elif p == op:
                            A_before = oA[s]
                            take = min(oA[s], q[e])
                            oA[s] = oA[s] - take
                            f = min(q[e] - take, left[s])
                            if f > 0:
                                _fill_rec(F, nf, ts[i], s, 0, f, op, A_before, rest_A[s], rest_ts[s], bb, ba,
                                          _ask_size(ask, lo, op), g[G_CUR], b0[s], q[e])
                                C[s, C_AT_PX_QTY] += f
                                left[s] -= f
                                cash[s] += f * op
                                if left[s] <= 1e-12 * qty:
                                    left[s] = 0.0
                                    done[s] = 1
                                    has[s] = 0
        changed = False
        for e in range(i, j):
            if kind[e] == 1:
                if snap[e] and g[G_SNAP] == 0:
                    r = nsn[0]
                    if r < SN.shape[0]:
                        SN[r, 0] = ts[i]
                        SN[r, 1] = 1 if live else 0
                        SN[r, 2] = g[G_T0] if live else -1
                    nsn[0] = r + 1
                _set_level(bid, ask, g, side[e], px[e] - lo, q[e], snap[e])
                changed = True
        for r in range(f0, min(nf[0], F.shape[0])):
            F[r, F_POST_BA] = g[G_BA] + lo if g[G_BA] >= 0 else -1
            F[r, F_POST_Q] = _ask_size(ask, lo, int(F[r, F_P]))
        if changed:
            bbn = _best_bid(g, lo)
            ban = g[G_BA] + lo if g[G_BA] >= 0 else -1
            if bbn != last_touch[0] or ban != last_touch[1]:
                r = ntm[0]
                TM[r, 0] = ts[i]
                TM[r, 1] = bbn
                TM[r, 2] = ban
                ntm[0] = r + 1
                last_touch[0], last_touch[1] = bbn, ban
        if changed and live:
            bbp = _best_bid(g, lo)
            for s in range(ns):
                if done[s] or not has[s]:
                    continue
                if trader[s] == ZERO:
                    p = bbp + dticks
                    if bbp >= 0 and p != opx[s]:
                        _rest_d(s, p, ask, lo, done, has, opx, oA, oB, ts[i], rest_ts, rest_A, C, g)
                        C[s, C_Z_REPRICE] += 1
                        continue
                    C[s, C_Z_KEEP] += 1
                op = opx[s]
                qobs = _ask_size(ask, lo, op)
                A, B = oA[s], oB[s]
                if qobs != A + B:
                    oA[s], oB[s] = _level_change(A, B, qobs, 0, 0.0)
        i = j


@njit(cache=True)
def trade_book_pass(ts, ex, kind, side, px, q, snap, ask, bidu, g, lo,
                    t_ex, t_px, t_q, t_idx_by_ex, t_ex_sorted,
                    best_d, best_sign, best_dloc, best_eq, t_qobs, t_ba, t_pos, tl_of, win_us):
    """Check 4 on one merged chunk in engine order (local time, trades first within a timestamp). For each buy
    trade, the displayed ask size at its price and the best ask when the engine sees it. For each drop in the
    displayed ask size at a price, the buy trades at that price within win_us of exchange time; each trade
    keeps its nearest drop."""
    n = ts.shape[0]
    i = 0
    while i < n:
        j = i
        while j < n and ts[j] == ts[i]:
            j += 1
        for e in range(i, j):
            if kind[e] == 0 and side[e] == 1:
                k = t_pos[0]
                t_qobs[k] = _ask_size(ask, lo, px[e])
                t_ba[k] = g[G_BA] + lo if g[G_BA] >= 0 else -1
                t_pos[0] = k + 1
        for e in range(i, j):
            if kind[e] == 1:
                old = _ask_size(ask, lo, px[e]) if side[e] == 1 else 0.0
                _set_level(bidu, ask, g, side[e], px[e] - lo, q[e], snap[e])
                if side[e] == 1 and not snap[e] and q[e] < old:
                    d = old - q[e]
                    te = ex[e]
                    a = np.searchsorted(t_ex_sorted, te - win_us)
                    b = np.searchsorted(t_ex_sorted, te + win_us, side="right")
                    for r in range(a, b):
                        t = t_idx_by_ex[r]
                        if t_px[t] != px[e]:
                            continue
                        dd = abs(t_ex[t] - te)
                        if dd < best_d[t]:
                            best_d[t] = dd
                            best_sign[t] = 1 if t_ex[t] > te else (-1 if t_ex[t] < te else 0)
                            best_dloc[t] = tl_of[t] - ts[e]
                            best_eq[t] = 1 if abs(d - t_q[t]) <= 1e-9 * max(1.0, d) else 0
        i = j
