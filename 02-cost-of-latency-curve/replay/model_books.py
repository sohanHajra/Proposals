"""Books simulated from Moallemi and Sağlam's Section 3 model, as RECOVERY_TEST.md sets them up.

The bid moves only at t0 + k dt, by a normal step of variance sigma^2 dt rounded to the tick, the ask is
the bid plus delta, and buyers come as a Poisson process at rate mu as buy trades at the ask.
"""

import math

import numpy as np

from engine import LEVEL, TRADE

BID_SIZE, ASK_SIZE, BUYER_SIZE = 1e6, 1.0, 2.0


def episode(rng, t0, dt_us, n_moves, sigma, delta, mu, tick, start_ticks, until_us):
    """Events for one episode, as lists (ts, kind, side, px, q, snap), and the bid path in ticks."""
    dticks = int(round(delta / tick))
    s = sigma * math.sqrt(dt_us / 1e6) / tick
    bid = [start_ticks]
    for _ in range(n_moves):
        bid.append(bid[-1] + int(np.rint(s * rng.standard_normal())))
    rows = [(t0 - 1, LEVEL, 0, bid[0], BID_SIZE, True), (t0 - 1, LEVEL, 1, bid[0] + dticks, ASK_SIZE, True)]
    for k in range(1, n_moves + 1):
        t = t0 + k * dt_us
        if bid[k] != bid[k - 1]:
            rows += [(t, LEVEL, 0, bid[k - 1], 0.0, False), (t, LEVEL, 1, bid[k - 1] + dticks, 0.0, False),
                     (t, LEVEL, 0, bid[k], BID_SIZE, False), (t, LEVEL, 1, bid[k] + dticks, ASK_SIZE, False)]
    t = t0 + rng.exponential(1e6 / mu)
    buys = []
    while t <= until_us:
        tu = int(math.ceil(t))
        k = min((tu - t0 - 1) // dt_us, n_moves) if tu > t0 else 0
        buys.append((tu, TRADE, 1, bid[max(k, 0)] + dticks, BUYER_SIZE, False))
        t += rng.exponential(1e6 / mu)
    return rows + buys, bid


def events(rows):
    rows = sorted(rows, key=lambda r: (r[0], r[1] != TRADE))
    cols = list(zip(*rows))
    return {"ts": np.array(cols[0], np.int64), "kind": np.array(cols[1], np.int8),
            "side": np.array(cols[2], np.int8), "px": np.array(cols[3], np.int64),
            "q": np.array(cols[4], float), "snap": np.array(cols[5], bool)}
