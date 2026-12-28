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
    """Buy side trade rows per second over the day. Each row of the trades file counts once."""
    keep = (trade_t >= day0) & (trade_t < day0 + DAY_S * 1_000_000)
    return float(np.count_nonzero(buy[keep])) / DAY_S


def order_starts(exch_t, buy):
    """First fill of each taker order: a run of consecutive rows with the same exchange timestamp and side."""
    start = np.ones(exch_t.size, bool)
    start[1:] = (exch_t[1:] != exch_t[:-1]) | (buy[1:] != buy[:-1])
    return start


def mu_buy_orders(trade_t, exch_t, buy, day0):
    """Buy side taker orders per second, fills of one order merged. The day is cut on trade_t of the first fill."""
    start = order_starts(exch_t, buy)
    keep = start & buy & (trade_t >= day0) & (trade_t < day0 + DAY_S * 1_000_000)
    return float(np.count_nonzero(keep)) / DAY_S


def runs_not_monotone(exch_t, buy, price):
    """Share of buy and of sell orders whose fill prices move against the taker's walk through the book."""
    start = order_starts(exch_t, buy)
    rid = np.cumsum(start) - 1
    step = np.diff(price)
    same = ~start[1:]
    bad_step = same & np.where(buy[1:], step < 0, step > 0)
    bad = np.zeros(rid[-1] + 1, bool) if rid.size else np.zeros(0, bool)
    bad[rid[1:][bad_step]] = True
    rbuy = buy[start]
    return {"buy": float(bad[rbuy].mean()) if rbuy.any() else 0.0,
            "sell": float(bad[~rbuy].mean()) if (~rbuy).any() else 0.0}


def ticks_in_window(t, mid, day0, delays_ms=DELAYS_MS, *, tick):
    """Mid changes in [s, s + dt) for windows starting each second, by delay. A cell is flagged when the
    mean count is below one. The mid is compared on the half tick grid, so float noise isn't a change."""
    keep = (t >= day0) & (t < day0 + DAY_S * 1_000_000)
    t, g = t[keep], np.rint(mid[keep] / (tick / 2))
    moves = t[1:][g[1:] != g[:-1]]
    starts = day0 + np.arange(1, DAY_S - 1) * 1_000_000
    out = {}
    for d in delays_ms:
        c = np.searchsorted(moves, starts + d * 1000, "left") - np.searchsorted(moves, starts, "left")
        share_zero = float(np.mean(c == 0))
        out[d] = {"median": float(np.median(c)), "mean": float(c.mean()), "share_zero": share_zero,
                  "share_any": 1.0 - share_zero, "flag_mean_below_1": bool(c.mean() < 1)}
    return out


def mid_changes(t, mid, day0, tick_size):
    """Changes of the mid in half ticks. Differences that round to zero are float noise, not changes."""
    keep = (t >= day0) & (t < day0 + DAY_S * 1_000_000)
    x = mid[keep] / (tick_size / 2)
    g = np.rint(x)
    halves = np.diff(g).astype(np.int64)
    noise = int(np.count_nonzero((np.diff(x) != 0) & (halves == 0)))
    return halves[halves != 0], float(np.max(np.abs(x - g))), noise


def describe(halves):
    a = np.abs(halves)
    s = np.sign(halves)
    return {"changes": int(halves.size), "lam_per_s": halves.size / DAY_S,
            "median_ticks": float(np.median(a)) / 2, "rms_ticks": float(np.sqrt(np.mean(a.astype(float) ** 2))) / 2,
            "share_half_tick": float(np.mean(a == 1)), "share_one_tick": float(np.mean(a == 2)),
            "share_up": float(np.mean(s > 0)), "share_same_sign_as_previous": float(np.mean(s[1:] == s[:-1])),
            "sum_sq_per_s": None}
