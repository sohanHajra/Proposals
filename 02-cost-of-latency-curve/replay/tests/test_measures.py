import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import measures  # noqa: E402

D0 = 1_790_812_800_000_000


def test_grid_carries_forward_and_back():
    t = D0 + np.array([5, 5, 10, 20]) * 1_000_000 + np.array([0, 300, 0, 999_999])
    g = measures.second_grid(t, np.array([1.0, 2.0, 3.0, 4.0]), D0)
    assert g[0] == 2.0 and g[5] == 2.0 and g[9] == 2.0 and g[10] == 3.0 and g[19] == 3.0 and g[-1] == 4.0


def test_sigma_of_a_known_walk():
    rng = np.random.default_rng(1)
    t = D0 + np.arange(86400) * 1_000_000
    mid = 100 + np.cumsum(rng.choice([-0.01, 0.01], 86400))
    s = measures.sigma_day(t, mid, D0)
    g = mid[::60]
    assert s == pytest.approx(math.sqrt(np.sum(np.diff(g) ** 2)), rel=1e-12)
    assert measures.sigma_per_sqrt_s(t, mid, D0) == pytest.approx(s / math.sqrt(86400))


def test_rows_outside_the_day_are_ignored():
    t = np.array([D0 - 1, D0, D0 + 86400 * 1_000_000])
    g = measures.second_grid(t, np.array([9.0, 1.0, 9.0]), D0)
    assert np.all(g == 1.0)
    assert measures.mu_buy(t, np.array([True, True, True]), D0) == pytest.approx(1 / 86400)


def test_ticks_in_window_counts_changes():
    # one mid change every 100 ms
    t = D0 + np.arange(0, 86400 * 10) * 100_000
    mid = np.arange(t.size, dtype=float)
    out = measures.ticks_in_window(t, mid, D0, (50, 100, 500))
    assert out[50]["share_zero"] == 0.0 and out[50]["median"] == 1.0
    assert out[100]["median"] == 1.0 and out[500]["median"] == 5.0


def test_ticks_ignore_repeated_mids():
    t = D0 + np.arange(0, 86400 * 10) * 100_000
    mid = np.zeros(t.size)
    out = measures.ticks_in_window(t, mid, D0, (500,))
    assert out[500]["median"] == 0.0 and out[500]["share_zero"] == 1.0
