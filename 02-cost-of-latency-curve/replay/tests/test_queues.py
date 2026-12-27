import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import queues as qu  # noqa: E402

TRADE, TICK = 0, 1


def walk(p, ahead, kinds, a, b, rng, qty=0.01):
    """The 01 walk for trades and ticks, written with the 02 queue functions."""
    A = [ahead] * 3
    B = [0.0] * 3
    filled = np.zeros(3)
    for k, px, q in zip(kinds, a, b):
        if k == TRADE:
            if px > p:
                continue
            for r in range(3):
                if filled[r] >= qty:
                    continue
                if px < p:
                    filled[r] = qty
                    continue
                A[r], f = qu.trade_at_price(A[r], q, qty - filled[r])
                filled[r] += f
                if filled[r] >= qty - 1e-12:
                    filled[r] = qty
            if (filled >= qty).all():
                break
            continue
        if px > p:
            continue
        qobs = q if px == p else 0.0
        for r in range(3):
            if filled[r] >= qty:
                continue
            u = rng.random() if qu.needs_draw(A[r], B[r], qobs, r) else 0.0
            A[r], B[r] = qu.level_change(A[r], B[r], qobs, r, u)
    return filled


def test_growth_goes_behind():
    for r in range(3):
        assert qu.level_change(1.0, 0.0, 3.0, r, 0.5) == (1.0, 2.0)


def test_cancel_rules():
    # 1 ahead, 1 behind, 1 cancelled
    assert qu.level_change(1.0, 1.0, 1.0, qu.FRONT, 0.0) == (0.0, 1.0)
    assert qu.level_change(1.0, 1.0, 1.0, qu.BACK, 0.0) == (1.0, 0.0)
    A, B = qu.level_change(1.0, 1.0, 1.0, qu.RANDOM, 0.5)
    assert A + B == pytest.approx(1.0) and 0.0 <= A <= 1.0
    assert qu.level_change(1.0, 1.0, 0.0, qu.RANDOM, 0.3) == (0.0, 0.0)


def test_trade_eats_ahead_then_fills():
    assert qu.trade_at_price(1.0, 0.6, 0.01) == pytest.approx((0.4, 0.0))
    assert qu.trade_at_price(0.4, 0.405, 0.01) == pytest.approx((0.0, 0.005))


def test_01_cases_again():
    # the cases in 01's tests/test_passive.py that use trades and ticks only
    rng = np.random.default_rng(1)
    f = walk(100, 1.0, [TRADE] * 3, [100, 100, 100], [0.6, 0.4, 0.01], rng)
    assert (f == 0.01).all()
    f = walk(100, 5.0, [TRADE], [99], [0.001], rng)
    assert (f == 0.01).all()
    f = walk(100, 1.0, [TICK, TICK, TRADE, TRADE], [100, 100, 100, 100], [2.0, 1.0, 0.5, 0.01], np.random.default_rng(1))
    assert f[0] == 0.01 and f[2] == 0.0


def random_paths(n, seed):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        kinds, a, b = [], [], []
        q = 3.0
        for _ in range(60):
            u = rng.random()
            if u < 0.45:
                q = max(0.0, q + rng.normal(0, 0.4))
                kinds.append(TICK); a.append(100.0 if rng.random() < 0.9 else 101.0); b.append(q)
            elif u < 0.455:
                kinds.append(TICK); a.append(99.0); b.append(1.0)
            else:
                kinds.append(TRADE); a.append(100.0 if rng.random() < 0.998 else 99.0); b.append(abs(rng.normal(0.06, 0.06)))
        yield kinds, a, b


def test_front_at_least_back():
    for kinds, a, b in random_paths(200, 3):
        f = walk(100.0, 3.0, kinds, a, b, np.random.default_rng(7))
        assert f[0] >= f[2]


def test_same_fills_as_01():
    try:
        sys.path.insert(0, str(HERE.parents[1] / "01-signal-to-fill" / "src"))
        from s2f.passive import walk as walk01
    except ImportError:
        pytest.skip("needs 01 packages; run with 01 .venv")
    for kinds, a, b in random_paths(500, 11):
        n = len(kinds)
        k = np.array(kinds); aa = np.array(a); bb = np.array(b)
        f01, _, _ = walk01(100.0, 3.0, k, aa, bb, np.zeros((n, 5)), np.zeros((n, 5)), np.random.default_rng(5))
        f02 = walk(100.0, 3.0, kinds, a, b, np.random.default_rng(5))
        assert np.array_equal(f01, f02)
