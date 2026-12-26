"""Per symbol day inputs: sigma from 1 minute mid changes as in Step 0, mu from buy side trades, and
the count of mid changes inside a window of each delay (Kirilenko, Sowers and Meng 2013).

Times are integer microseconds; day0 is 00:00 UTC of the day.
"""

import math

import numpy as np

DAY_S = 86400
DELAYS_MS = (1, 10, 50, 100, 250, 500)


def second_grid(t, mid, day0):
    """Last mid in each second of the day, carried forward over quiet seconds and back over the first ones."""
    keep = (t >= day0) & (t < day0 + DAY_S * 1_000_000)
    t, mid = t[keep], mid[keep]
    if t.size == 0:
        raise ValueError("no quotes inside the day")
    sec = (t - day0) // 1_000_000
    last = np.r_[sec[1:] != sec[:-1], True]
    grid = np.full(DAY_S, np.nan)
    grid[sec[last]] = mid[last]
    idx = np.where(np.isnan(grid), 0, np.arange(DAY_S))
    np.maximum.accumulate(idx, out=idx)
    grid = grid[idx]
    first = np.flatnonzero(~np.isnan(grid))[0]
    grid[:first] = grid[first]
    return grid


def sigma_day(t, mid, day0, every_s=60):
    g = second_grid(t, mid, day0)[::every_s]
    return float(math.sqrt(np.sum(np.diff(g) ** 2)))


def sigma_per_sqrt_s(t, mid, day0):
    return sigma_day(t, mid, day0) / math.sqrt(DAY_S)


def mu_buy(trade_t, buy, day0):
    """Buy side trades per second over the day. Each row of the trades file counts once."""
    keep = (trade_t >= day0) & (trade_t < day0 + DAY_S * 1_000_000)
    return float(np.count_nonzero(buy[keep])) / DAY_S


def ticks_in_window(t, mid, day0, delays_ms=DELAYS_MS):
    """Mid changes in [s, s + dt) for windows starting each second; median and share with none, by delay."""
    keep = (t >= day0) & (t < day0 + DAY_S * 1_000_000)
    t, mid = t[keep], mid[keep]
    moves = t[1:][mid[1:] != mid[:-1]]
    starts = day0 + np.arange(1, DAY_S - 1) * 1_000_000
    out = {}
    for d in delays_ms:
        c = np.searchsorted(moves, starts + d * 1000, "left") - np.searchsorted(moves, starts, "left")
        out[d] = {"median": float(np.median(c)), "mean": float(c.mean()), "share_zero": float(np.mean(c == 0))}
    return out
