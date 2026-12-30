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


def episode_arrays(rng, t0, dt_us, n_moves, sigma, delta, mu, tick, start_ticks, until_us):
    """episode() with numpy, for a generator used by this one episode only: it draws buyers in blocks, so
    the generator ends past where episode() leaves it. Returns columns in episode()'s row order."""
    dticks = int(round(delta / tick))
    s = sigma * math.sqrt(dt_us / 1e6) / tick
    steps = np.rint(s * rng.standard_normal(n_moves)).astype(np.int64)
    bid = np.concatenate([[start_ticks], start_ticks + np.cumsum(steps)])
    k = np.flatnonzero(bid[1:] != bid[:-1]) + 1
    t = t0 + k * dt_us
    m = len(k)
    ts = np.concatenate([[t0 - 1, t0 - 1], np.repeat(t, 4)])
    side = np.concatenate([[0, 1], np.tile([0, 1, 0, 1], m)])
    px = np.empty(2 + 4 * m, np.int64)
    px[:2] = bid[0], bid[0] + dticks
    px[2::4], px[3::4], px[4::4], px[5::4] = bid[k - 1], bid[k - 1] + dticks, bid[k], bid[k] + dticks
    q = np.empty(2 + 4 * m)
    q[:2] = BID_SIZE, ASK_SIZE
    q[2::4], q[3::4], q[4::4], q[5::4] = 0.0, 0.0, BID_SIZE, ASK_SIZE
    snap = np.zeros(2 + 4 * m, bool)
    snap[:2] = True
    scale = 1e6 / mu
    block = max(16, int(2 * (until_us - t0) / scale) + 16)
    gaps = rng.exponential(scale, block)
    tb = np.cumsum(np.concatenate([[float(t0)], gaps]))[1:]
    while tb[-1] <= until_us:
        more = rng.exponential(scale, block)
        tb = np.concatenate([tb, np.cumsum(np.concatenate([[tb[-1]], more]))[1:]])
    tb = tb[tb <= until_us]
    tu = np.ceil(tb).astype(np.int64)
    kb = np.where(tu > t0, np.minimum((tu - t0 - 1) // dt_us, n_moves), 0)
    nb = len(tu)
    return {"ts": np.concatenate([ts, tu]), "kind": np.concatenate([np.full(len(ts), LEVEL), np.full(nb, TRADE)]),
            "side": np.concatenate([side, np.ones(nb, np.int64)]),
            "px": np.concatenate([px, bid[np.maximum(kb, 0)] + dticks]),
            "q": np.concatenate([q, np.full(nb, BUYER_SIZE)]), "snap": np.concatenate([snap, np.zeros(nb, bool)])}


def sort_events(cols):
    """events() for columns: by time, trades first, otherwise in the order given."""
    o = np.lexsort((cols["kind"] != TRADE, cols["ts"]))
    return {"ts": cols["ts"][o].astype(np.int64), "kind": cols["kind"][o].astype(np.int8),
            "side": cols["side"][o].astype(np.int8), "px": cols["px"][o].astype(np.int64),
            "q": cols["q"][o].astype(float), "snap": cols["snap"][o].astype(bool)}
