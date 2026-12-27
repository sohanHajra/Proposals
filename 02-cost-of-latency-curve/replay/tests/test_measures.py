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
    out = measures.ticks_in_window(t, mid, D0, (50, 100, 500), tick=1.0)
    assert out[50]["share_zero"] == 0.0 and out[50]["median"] == 1.0
    assert out[100]["median"] == 1.0 and out[500]["median"] == 5.0


def test_ticks_ignore_repeated_mids():
    t = D0 + np.arange(0, 86400 * 10) * 100_000
    mid = np.zeros(t.size)
    out = measures.ticks_in_window(t, mid, D0, (500,), tick=1.0)
    assert out[500]["median"] == 0.0 and out[500]["share_zero"] == 1.0


def test_fills_of_one_order_merge():
    ms = 1000
    ex = D0 + np.array([1, 1, 1, 2, 2, 2, 3, 3]) * ms
    buy = np.array([1, 1, 0, 1, 0, 1, 1, 1], bool)
    # runs: buy(2), sell, buy, sell, buy, buy(2) at ms 3
    assert measures.order_starts(ex, buy).tolist() == [1, 0, 1, 1, 1, 1, 1, 0]
    assert measures.mu_buy_orders(ex, ex, buy, D0) == pytest.approx(4 / 86400)
    assert measures.mu_buy(ex, buy, D0) == pytest.approx(6 / 86400)


def test_order_cut_on_first_fill_local_time():
    ex = np.array([D0 - 1, D0 - 1, D0 + 5])
    local = np.array([D0 - 1, D0 + 2, D0 + 7])
    buy = np.array([True, True, True])
    assert measures.mu_buy_orders(local, ex, buy, D0) == pytest.approx(1 / 86400)


def test_not_monotone_share():
    ex = D0 + np.array([1, 1, 2, 2, 3, 3]) * 1000
    buy = np.array([1, 1, 1, 1, 0, 0], bool)
    px = np.array([10.0, 10.1, 10.2, 10.1, 9.0, 9.1])
    out = measures.runs_not_monotone(ex, buy, px)
    assert out["buy"] == pytest.approx(0.5) and out["sell"] == pytest.approx(1.0)


def test_flag_on_mean():
    # bursts of four changes every 3 s: median 0 but mean 4/3 at 10 ms, mean 1/3 at 1 ms
    base = np.arange(0, 86400, 3) * 1_000_000
    t = np.sort(D0 + np.concatenate([base + k * 1000 for k in range(4)]))
    mid = np.arange(t.size, dtype=float)
    c = measures.ticks_in_window(t, mid, D0, (10,), tick=1.0)[10]
    assert c["median"] == 0.0 and c["share_any"] == pytest.approx(1 / 3, abs=1e-4)
    assert c["mean"] == pytest.approx(4 / 3, abs=1e-3) and c["flag_mean_below_1"] is False
    c = measures.ticks_in_window(t, mid, D0, (1,), tick=1.0)[1]
    assert c["mean"] == pytest.approx(1 / 3, abs=1e-3) and c["flag_mean_below_1"] is True


def test_float_noise_in_the_mid_is_not_a_change():
    # a real half tick change every 100 ms, and float noise from (bid + ask) / 2 in between
    tick = 1e-5
    t = D0 + np.arange(0, 86400 * 20) * 50_000
    k = np.arange(t.size) // 2
    bid = 0.00731 + k * tick / 2
    mid = (bid + (bid + 2 * tick)) / 2 - tick + np.where(np.arange(t.size) % 2, 3e-18, 0.0)
    assert np.count_nonzero(np.diff(mid)) > np.count_nonzero(np.diff(k))
    out = measures.ticks_in_window(t, mid, D0, (100, 500), tick=tick)
    assert out[100]["mean"] == pytest.approx(1.0, abs=1e-3) and out[500]["mean"] == pytest.approx(5.0, abs=1e-3)


def test_tick_is_required():
    with pytest.raises(TypeError):
        measures.ticks_in_window(np.array([D0]), np.array([1.0]), D0)
