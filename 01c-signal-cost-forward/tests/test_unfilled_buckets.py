import numpy as np

from s2fc import paths  # noqa: F401
from s2f.replay import Book
from s2f.signals import make_signal_decisions
from s2f.taker_followups import walk_px, taker_arrays
from s2fc.unfilled import walk_parts, arrays, registered
from s2fc.buckets import band_decisions


def synthetic(n=4000, seed=3):
    rng = np.random.default_rng(seed)
    ts = np.sort(rng.integers(0, 3_000 * 10**6, n)).astype(np.int64)
    ts[0] = 0
    mid = 100 + np.cumsum(rng.choice([-0.1, 0, 0.1], n))
    bid = np.round(mid - 0.05, 1); ask = bid + 0.1
    bq = rng.exponential(0.02, n).astype(np.float32); aq = rng.exponential(0.02, n).astype(np.float32)
    k = np.arange(0, n, 3)
    sts = ts[k] + 500
    sb = np.stack([bid[k] - 0.1 * i for i in range(5)], 1); sa = np.stack([ask[k] + 0.1 * i for i in range(5)], 1)
    q = rng.exponential(0.003, (len(k), 5))
    S = {1: dict(snap_ts=sts, snap_px=sb, snap_q=q), -1: dict(snap_ts=sts, snap_px=-sa, snap_q=q)}
    return Book(ts, bid, bq, ask, aq), S


def test_walk_parts_gives_walk_px_exactly():
    book, S = synthetic()
    rng = np.random.default_rng(0)
    ta = np.sort(rng.integers(10**6, 2_900 * 10**6, 500)).astype(np.int64)
    side = rng.choice([-1, 1], 500)
    p, fl = walk_px(book, S, ta, side, True, 0.01)
    notional, rem, last, width, fl2 = walk_parts(book, S, ta, side, 0.01)
    assert np.array_equal(fl, fl2) and fl.any() and (~fl).any()
    assert np.array_equal(p, (notional + rem * last) / 0.01)


def test_baseline_equals_taker_arrays_and_penalty_only_raises_cost():
    book, S = synthetic()
    rng = np.random.default_rng(1)
    t = np.sort(rng.choice(book.ts[100:-100], 300, replace=False)).astype(np.int64)
    side = rng.choice([-1, 1], 300)
    a = taker_arrays(book, S, t, side, True, 0.01)
    base, wide, flag = arrays(book, S, t, side, 0.01)
    assert np.array_equal(base, a["S_walk"]) and np.array_equal(flag, a["flag_walk"])
    assert (wide >= base - 1e-12).all() and (wide[flag] > base[flag]).all()
    r = registered(book, S, t, side, 0.01, a["S_walk"])
    assert r["baseline_equals_c1_walk"] and r["full_fills_n_decisions"] == int((~flag.any(1)).sum())


def test_strong_bucket_is_exactly_c1():
    book, _ = synthetic(n=60000)
    thr = 0.6
    t, side, ng, _ = make_signal_decisions(book, thr)
    t2, side2, ng2 = band_decisions(book, thr, None)
    assert len(t) > 0 and np.array_equal(t, t2) and np.array_equal(side, side2) and ng == ng2


def test_band_decisions_stay_in_band():
    from s2f.signals import imbalance
    book, _ = synthetic(n=60000)
    t, side, _ = band_decisions(book, 0.2, 0.5)
    i = np.searchsorted(book.ts, t, "right") - 1
    a = np.abs(imbalance(book.bid_qty[i], book.ask_qty[i]))
    assert len(t) > 0 and (a >= 0.2).all() and (a < 0.5).all()
    assert (np.diff(t) >= 10**6).all()
