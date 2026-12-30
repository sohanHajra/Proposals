"""The trader who reprices every dt with no delay."""

import math
import os
import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "solver"))
import engine as E  # noqa: E402
import fast_engine as F  # noqa: E402
import model_books as MB  # noqa: E402
import real_window as RW  # noqa: E402
from test_fast_engine import DAY0, DELTA, POINTS, RAW, T0, TICK, same, simulated  # noqa: E402

L, TR = E.LEVEL, E.TRADE


def reprice_settings(delays):
    st = [E.Setting("cross")]
    for bt in (False, True):
        st += [E.Setting("zero", queue=q, bid_through=bt) for q in E.RULES]
        st += [E.Setting("reprice", d, q, bid_through=bt) for d in delays for q in E.RULES]
    return st


def one(rows, settings, delta=2.0, T=1.0):
    res = E.run_day(MB.events(rows), 0, 1.0, delta, {}, settings, T=T, episodes=[T0])
    fast = F.run_day(MB.events(rows), 0, 1.0, delta, {}, settings, T=T, episodes=[T0], lo=50, size=100)
    assert same(res, fast) == 0.0
    return {k: v[0] for k, v in res["values"].items()}


def test_stale_order_is_picked_off_between_repricings():
    rows = [(T0 - 1, L, 0, 100, 5.0, True), (T0 - 1, L, 1, 102, 1.0, True),
            (T0 + 10_000, L, 0, 103, 1.0, False), (T0 + 10_000, L, 1, 102, 0.0, False),
            (T0 + 10_000, L, 1, 105, 1.0, False), (T0 + 60_000, TR, 1, 105, 2.0, False)]
    st = [E.Setting("zero"), E.Setting("reprice", 1), E.Setting("reprice", 100),
          E.Setting("reprice", 100, bid_through=True)]
    v = one(rows, st)
    assert v["zero/front"] == pytest.approx(5.0)
    assert v["reprice/1ms/front"] == pytest.approx(5.0)
    assert v["reprice/100ms/front"] == pytest.approx(2.0)
    assert v["reprice/100ms/front/bid_through"] == pytest.approx(2.0)


def test_reprice_waits_for_its_slot_when_the_bid_falls():
    rows = [(T0 - 1, L, 0, 100, 5.0, True), (T0 - 1, L, 1, 102, 1.0, True),
            (T0 + 10_000, L, 0, 100, 0.0, False), (T0 + 10_000, L, 0, 98, 5.0, False),
            (T0 + 10_000, L, 1, 102, 0.0, False), (T0 + 10_000, L, 1, 100, 1.0, False),
            (T0 + 50_000, TR, 1, 100, 2.0, False), (T0 + 150_000, TR, 1, 100, 2.0, False)]
    v = one(rows, [E.Setting("zero"), E.Setting("reprice", 100)])
    assert v["zero/front"] == pytest.approx(0.0)
    assert v["reprice/100ms/front"] == pytest.approx(0.0)
    rows[-1] = (T0 + 150_000, TR, 1, 101, 2.0, False)
    v = one(rows, [E.Setting("zero"), E.Setting("reprice", 100)])
    assert v["reprice/100ms/front"] == pytest.approx(0.0)


@pytest.mark.parametrize("d", [1, 10, 100, 500])
def test_same_values_as_engine_on_simulated_books(d):
    n_eps = 4 if d < 50 else 20
    ev, starts, _ = simulated("btc_like", d, n_eps, 20261230 + d)
    st = reprice_settings(tuple(sorted({1, 10, d})))
    a = E.run_day(ev, 0, TICK, DELTA, {}, st, episodes=starts)
    b = F.run_day(ev, 0, TICK, DELTA, {}, st, episodes=starts, lo=900_000, size=200_000)
    assert same(a, b) == 0.0


@pytest.mark.parametrize("point", sorted(POINTS))
@pytest.mark.parametrize("d", [1, 50, 500])
def test_equals_zero_latency_when_the_bid_only_moves_on_its_grid(point, d):
    """On the model's books the bid moves only at t0 + k dt, so repricing then misses nothing: model D0
    with the Poisson chance, which costs nothing."""
    ev, starts, _ = simulated(point, d, 6 if d == 1 else 40, 7 + d)
    st = [E.Setting("cross")] + [E.Setting(t, d, q) if t == "reprice" else E.Setting(t, queue=q)
                                 for q in E.RULES for t in ("zero", "reprice")]
    b = F.run_day(ev, 0, TICK, DELTA, {}, st, episodes=starts, lo=900_000, size=200_000)
    for q in E.RULES:
        x, y = np.asarray(b["values"][f"zero/{q}"]), np.asarray(b["values"][f"reprice/{d}ms/{q}"])
        assert np.array_equal(x, y)


def test_costs_more_the_slower_it_reprices_when_the_bid_moves_off_grid():
    sigma, mu = POINTS["btc_like"]
    rng = np.random.default_rng(11)
    rows, starts = [], []
    for e in range(150):
        t0 = T0 + e * 20_000_000
        r, _ = MB.episode(rng, t0, 1000, 10_001, sigma * 3, DELTA, mu, TICK, 1_000_000, t0 + 10.001e6)
        rows += r
        starts.append(t0)
    ev = MB.events(rows)
    st = [E.Setting("cross"), E.Setting("zero")] + [E.Setting("reprice", d) for d in (1, 10, 100, 500)]
    b = F.run_day(ev, 0, TICK, DELTA, {}, st, episodes=starts, lo=900_000, size=200_000)
    v = {k: np.asarray(x) for k, x in b["values"].items()}
    assert np.array_equal(v["zero/front"], v["reprice/1ms/front"])
    lc = [E.lc(b["values"], f"reprice/{d}ms/front", "zero/front") for d in (10, 100, 500)]
    assert 0 < lc[0] < lc[1] < lc[2] < 1


@pytest.mark.skipif(not (RAW / "binance-futures_incremental_book_L2_2026-10-01_BTCUSDT.csv.gz").exists(),
                    reason="needs the BTCUSDT 2026-10-01 files")
def test_same_values_on_ten_real_minutes():
    ev, lo, size = RW.window(RAW / "binance-futures_incremental_book_L2_2026-10-01_BTCUSDT.csv.gz",
                             RAW / "binance-futures_trades_2026-10-01_BTCUSDT.csv.gz", 0.1, DAY0,
                             DAY0 + 600_000_000)
    st = reprice_settings((1, 10, 100, 500))
    eps = [DAY0 + k * 30_000_000 for k in range(19)]
    a = E.run_day(ev, DAY0, 0.1, 0.10098782425765215, {}, st, qty=0.001, episodes=eps)
    b = F.run_day(ev, DAY0, 0.1, 0.10098782425765215, {}, st, qty=0.001, episodes=eps, lo=lo, size=size)
    assert same(a, b) == 0.0
