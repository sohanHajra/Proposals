"""A short window of one real symbol day as engine events, for checking the compiled engine against engine.py.

A window that starts after the day's first rows opens with the book as rebuilt up to its start, written as
one snapshot just before it, so both engines start from the same book.
"""

import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "solver"))
import book  # noqa: E402
import fast_engine  # noqa: E402
import tardis  # noqa: E402
from engine import LEVEL  # noqa: E402

DELAYS_MS = (1, 10, 50, 100, 250, 500)


def window(l2_path, trades_path, tick, t_from, t_to):
    """Events in [t_from, t_to), the day's array bounds, and the touch at t_from (best bid, best ask in ticks)."""
    lo = size = bk = None
    rows = []
    for ts, snap, side, price, amt in tardis.l2_chunks(l2_path):
        pidx, _ = tardis.ticks(price, tick)
        if lo is None:
            lo, size = fast_engine.bounds(pidx)
            bk = book.Book(lo, size)
        if ts[0] >= t_to:
            break
        pre = ts < t_from
        if pre.any():
            z = np.zeros(0, np.int64)
            book.apply(bk.bid, bk.ask, bk.lo, bk.s, ts[pre], snap[pre], side[pre], pidx[pre], amt[pre], z,
                       np.zeros(0), np.zeros(0, bool), 0, 0, np.zeros(1), False, z, z, z, 0)
        w = (ts >= t_from) & (ts < t_to)
        if w.any():
            rows.append((ts[w], snap[w], side[w], pidx[w], amt[w]))
    seed = []
    if bk.s[0] >= 0 or bk.s[1] >= 0:
        for sd, arr in ((0, bk.bid), (1, bk.ask)):
            j = np.flatnonzero(arr > 0)
            seed.append((np.full(len(j), t_from - 1, np.int64), np.ones(len(j), bool), np.full(len(j), sd, np.int8),
                         j + lo, arr[j]))
    l2 = tuple(np.concatenate(c) for c in zip(*(seed + rows)))
    tt, tpx, tb, ta = trades_with_amount(trades_path)
    k = (tt >= t_from) & (tt < t_to)
    tpi, _ = tardis.ticks(tpx[k], tick)
    ev = fast_engine.merge(l2, (tt[k], tpi, tb[k], ta[k]))
    return ev, lo, size


def trades_with_amount(path):
    df = pd.read_csv(path, usecols=["local_timestamp", "side", "price", "amount"],
                     dtype={"local_timestamp": np.int64, "side": "category", "price": np.float64,
                            "amount": np.float64})
    return (df["local_timestamp"].to_numpy(), df["price"].to_numpy(), (df["side"].to_numpy() == "buy"),
            df["amount"].to_numpy())


def premia(sigma, delta, mu, T=10.0, delays=DELAYS_MS):
    from msdp import arrivals
    out, lcs = {}, {}
    for d in delays:
        sol = arrivals.solve(sigma, delta, mu, d / 1000, T, arrivals="poisson")
        for c in ("section3", "figure6"):
            out[(d, c)] = sol.premia[c]
            lcs[(d, c)] = sol.lc[c]
    return out, lcs


def unit(mid, min_qty, step, min_notional):
    """Smallest order Binance takes at this mid, rounded up to the step."""
    x = max(min_qty, min_notional / mid)
    return math.ceil(x / step - 1e-9) * step


def first_touch_mid(ev, tick):
    """Mid after the window's first timestamp, which is the opening snapshot."""
    lv = (ev["kind"] == LEVEL) & (ev["ts"] == ev["ts"][ev["kind"] == LEVEL][0])
    bids = ev["px"][lv & (ev["side"] == 0) & (ev["q"] > 0)]
    asks = ev["px"][lv & (ev["side"] == 1) & (ev["q"] > 0)]
    return (bids.max() + asks.min()) / 2 * tick
