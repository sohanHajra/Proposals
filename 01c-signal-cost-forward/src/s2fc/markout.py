"""Net value of the signal, kept apart from the cost of waiting (secondary, PREREGISTRATION.md).
Never enters the verdict.

For each C1 decision at delay d in {1, 500} ms, with walk fill price P(d) (01's walk_px, primary tie
rule), the gross markout at horizon h in {1, 10, 60} s after arrival is
    side * (mid at t + d + h  minus  P(d)), in bps of the mid at t.
The mid is the last top of book row at or before that time. A decision whose window from arrival to
arrival plus h overlaps a feed gap over 1 s, or runs past the last row, is dropped for that horizon.
Net markout is gross minus 10 bps, 5 bps taker fee in and 5 out. It leaves out the exit spread and
any impact, so it flatters the signal.
"""
import numpy as np

from . import paths  # noqa: F401
from s2f.taker import mean_ci
from s2f.taker_followups import walk_px, mid_vec

DELAYS = (1, 500)
HORIZONS_S = (1, 10, 60)
FEE_IN_BPS = 5.0
FEE_OUT_BPS = 5.0
GAP_US = 10**6


def gap_overlap(book, lo, hi):
    """True where [lo, hi] overlaps a feed gap over 1 s or runs past the last row."""
    d = np.diff(book.ts)
    gi = np.flatnonzero(d > GAP_US)
    bad = hi > book.ts[-1]
    for g in gi:
        gs, ge = book.ts[g], book.ts[g + 1]
        bad |= (lo < ge) & (hi > gs)
    return bad


def run(book, S, t, side, qty):
    mid0 = mid_vec(book, t, True)
    out = dict(fees_bps=dict(entry=FEE_IN_BPS, exit=FEE_OUT_BPS), n_decisions=int(len(t)))
    for d in DELAYS:
        ta = t + d * 1000
        P, _ = walk_px(book, S, ta, side, True, qty)
        for h in HORIZONS_S:
            te = ta + h * 10**6
            keep = ~gap_overlap(book, ta, te)
            g = side * (mid_vec(book, te, True) - P) / mid0 * 1e4
            gk, tk = g[keep], t[keep]
            key = f"d{d}ms_h{h}s"
            if len(gk) < 2:
                out[key] = dict(n_kept=int(len(gk)), n_dropped=int((~keep).sum()))
                continue
            m, ci = mean_ci(gk, tk)
            net = gk - FEE_IN_BPS - FEE_OUT_BPS
            mn, cin = mean_ci(net, tk)
            out[key] = dict(n_kept=int(len(gk)), n_dropped=int((~keep).sum()),
                            gross=dict(mean=m, ci95=ci), net=dict(mean=mn, ci95=cin),
                            net_above_zero=bool(cin[0] > 0), net_below_zero=bool(cin[1] < 0))
    return out
