"""The part of the order five levels can't fill (registered next to C1, PREREGISTRATION.md).

01's walk (s2f.taker_followups.walk_px) prices whatever the ticker touch and the five snapshot
levels worse than it can't fill at the last level used. C1 keeps that rule unchanged, so 01.c stays
a like for like forward check of 01.b. Next to it, on every day,
  five_width   the unfilled rest priced beyond the last level used by the width of the snapshot's
               own five levels on the side being taken at arrival (fifth level minus first), one
               tick if that width is zero. A sensitivity, not a bound.
  full_fills   only the decisions five levels fill in full at every delay. A selection toward
               thicker books, not a correction.
The walk below is 01's walk step for step. It also returns the unfilled rest, the last level and the
width, and tests/test_unfilled.py checks it gives walk_px's prices and flags exactly.
"""
import numpy as np

from . import paths  # noqa: F401
from s2f.replay import book_index_at
from s2f.taker import DELAYS_MS, slope_blocks, mean_ci
from s2f.taker_followups import mid_vec

J1, J500 = 0, len(DELAYS_MS) - 1
TICK = 0.1
C1_MIN_MEAN_500 = 0.1


def walk_parts(book, S, ta, side, qty, tie_after=True):
    k = np.maximum(book_index_at(book, ta, tie_after), 0)
    px0 = np.where(side > 0, book.ask_px[k], book.bid_px[k])
    q0 = np.where(side > 0, book.ask_qty[k], book.bid_qty[k]).astype(float)
    take = np.minimum(qty, q0)
    rem = qty - take
    notional = take * px0
    last = px0.copy()
    width = np.full(len(ta), np.nan)
    for sd in (1, -1):
        sel = np.where(side == sd)[0]
        if len(sel) == 0:
            continue
        opp = S[-sd]
        ks = np.searchsorted(opp["snap_ts"], ta[sel], "right" if tie_after else "left") - 1
        ok = ks >= 0
        lv_px = opp["snap_px"][np.maximum(ks, 0)] * (-sd)
        lv_q = opp["snap_q"][np.maximum(ks, 0)]
        width[sel] = np.where(ok, np.abs(lv_px[:, 4] - lv_px[:, 0]), np.nan)
        for L in range(5):
            p = lv_px[:, L]; q = lv_q[:, L]
            worse = (p > px0[sel]) if sd > 0 else (p < px0[sel])
            use = ok & worse & (rem[sel] > 1e-12)
            f = np.where(use, np.minimum(rem[sel], q), 0.0)
            notional[sel] += f * p
            rem[sel] -= f
            last[sel] = np.where(f > 0, p, last[sel])
    flag = rem > 1e-12
    rem = np.where(flag, rem, 0.0)
    return notional, rem, last, width, flag


def arrays(book, S, t, side, qty):
    n, nd = len(t), len(DELAYS_MS)
    mid0 = mid_vec(book, t, True)
    base = np.zeros((n, nd)); wide = np.zeros((n, nd)); flag = np.zeros((n, nd), bool)
    for j, dms in enumerate(DELAYS_MS):
        ta = t + int(dms) * 1000
        notional, rem, last, width, fl = walk_parts(book, S, ta, side, qty)
        w = np.where(np.isfinite(width) & (width > 0), width, TICK)
        base[:, j] = side * ((notional + rem * last) / qty - mid0) / mid0 * 1e4
        wide[:, j] = side * ((notional + rem * (last + side * w)) / qty - mid0) / mid0 * 1e4
        flag[:, j] = fl
    return base, wide, flag


def line(S, t):
    dS = S - S[:, [0]]
    b, ci = slope_blocks(dS, t)
    m, mci = mean_ci(dS[:, J500], t)
    return dict(slope_bps_per_logms=dict(est=b, ci95=ci), mean_dS_500ms=dict(mean=m, ci95=mci),
                day_rules=dict(slope_interval_above_zero=bool(ci[0] > 0), slope_interval_below_zero=bool(ci[1] < 0),
                               mean_dS_500ms_at_least_0_1=bool(m >= C1_MIN_MEAN_500)))


def registered(book, S, t, side, qty, walk_S=None):
    """The width penalty and the full fills subset for one day. walk_S, if given, is C1's own walk
    shortfall, and the baseline here must equal it exactly."""
    base, wide, flag = arrays(book, S, t, side, qty)
    out = dict(share_not_filled_by_five_levels_by_delay_ms={int(d): float(flag[:, j].mean()) for j, d in enumerate(DELAYS_MS)})
    if walk_S is not None:
        out["baseline_equals_c1_walk"] = bool(np.array_equal(base, walk_S))
    out["five_width"] = line(wide, t)
    keep = ~flag.any(1)
    out["full_fills"] = line(base[keep], t[keep]) if keep.sum() > 1 else None
    out["full_fills_n_decisions"] = int(keep.sum())
    out["full_fills_share_kept"] = float(keep.mean()) if len(keep) else None
    return out
