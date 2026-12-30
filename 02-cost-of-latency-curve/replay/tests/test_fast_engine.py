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

T0 = 1_000_000_000
DELTA = 0.058
TICK = DELTA / 1000
MU_GS = 12.03 / 60
POINTS = {"goldman_r035": (0.35 * DELTA / math.sqrt(0.1), MU_GS), "btc_like": (0.15 * DELTA / math.sqrt(0.1), 3.77)}
RAW = Path(os.environ.get("TARDIS_RAW", HERE.parents[2] / "data" / "raw" / "tardis"))
DAY0 = 1790812800 * 1_000_000


def all_settings(delays):
    st = [E.Setting("cross")]
    for bt in (False, True):
        st += [E.Setting("zero", queue=q, bid_through=bt) for q in E.RULES]
        st += [E.Setting("delay", d, q, a, c, bt) for d in delays for q in E.RULES for a in E.ARRIVALS
               for c in ("section3", "figure6")]
    return st


def same(a, b):
    """Every key, every episode: identical floats, NaN in the same places."""
    assert a["values"].keys() == b["values"].keys()
    worst = 0.0
    for k in a["values"]:
        x, y = np.asarray(a["values"][k], float), np.asarray(b["values"][k], float)
        assert np.array_equal(np.isnan(x), np.isnan(y)), k
        ok = ~np.isnan(x)
        worst = max(worst, float(np.max(np.abs(x[ok] - y[ok]), initial=0.0)))
        assert np.array_equal(x[ok], y[ok]), (k, worst)
    for k in ("episodes", "skipped", "short_book", "no_bid_at_decision"):
        assert a[k] == b[k], k
    return worst


def simulated(point, d, n_eps, seed):
    sigma, mu = POINTS[point]
    dt = d * 1000
    n = 10_000 // d
    rng = np.random.default_rng(seed)
    rows, starts = [], []
    for e in range(n_eps):
        t0 = T0 + e * 20_000_000
        r, _ = MB.episode(rng, t0, dt, n + 1, sigma, DELTA, mu, TICK, 1_000_000, t0 + 10e6 + dt)
        rows += r
        starts.append(t0)
    prem, _ = RW.premia(sigma, DELTA, mu, delays=(d,))
    return MB.events(rows), starts, prem


@pytest.mark.parametrize("d", [1, 10, 50, 100, 250, 500])
@pytest.mark.parametrize("point", sorted(POINTS))
def test_same_values_as_engine_on_simulated_books(point, d):
    n_eps = 6 if d < 50 else 30
    ev, starts, prem = simulated(point, d, n_eps, 20261229 + d)
    st = all_settings((d,))
    a = E.run_day(ev, 0, TICK, DELTA, prem, st, episodes=starts)
    b = F.run_day(ev, 0, TICK, DELTA, prem, st, episodes=starts, lo=900_000, size=200_000)
    assert same(a, b) == 0.0


def test_chunked_feeds_give_the_same_values():
    ev, starts, prem = simulated("btc_like", 100, 20, 5)
    st = all_settings((100,))
    whole = F.run_day(ev, 0, TICK, DELTA, prem, st, episodes=starts, lo=900_000, size=200_000)
    r = F.FastRun(st, prem, TICK, DELTA, starts, 900_000, 200_000)
    cuts = np.flatnonzero(np.diff(ev["ts"]) != 0)[::997] + 1
    for a, b in zip(np.concatenate([[0], cuts]), np.concatenate([cuts, [len(ev["ts"])]])):
        r.feed({k: v[a:b] for k, v in ev.items()}, final=b == len(ev["ts"]))
    assert same(whole, r.result()) == 0.0


def test_vector_episode_matches_the_loop():
    for d, (sigma, mu) in [(1, POINTS["goldman_r035"]), (100, POINTS["btc_like"]), (500, POINTS["btc_like"])]:
        dt = d * 1000
        a, _ = MB.episode(np.random.default_rng(3), T0, dt, 10_000 // d + 1, sigma, DELTA, mu, TICK, 1_000_000,
                          T0 + 10e6 + dt)
        b = MB.episode_arrays(np.random.default_rng(3), T0, dt, 10_000 // d + 1, sigma, DELTA, mu, TICK, 1_000_000,
                              T0 + 10e6 + dt)
        x, y = MB.events(a), MB.sort_events(b)
        for k in x:
            assert np.array_equal(x[k], y[k]), (d, k)


@pytest.mark.skipif(not (RAW / "binance-futures_incremental_book_L2_2026-10-01_BTCUSDT.csv.gz").exists(),
                    reason="needs the BTCUSDT 2026-10-01 files")
def test_same_values_on_ten_real_minutes():
    ev, lo, size = RW.window(RAW / "binance-futures_incremental_book_L2_2026-10-01_BTCUSDT.csv.gz",
                             RAW / "binance-futures_trades_2026-10-01_BTCUSDT.csv.gz", 0.1, DAY0,
                             DAY0 + 600_000_000)
    prem, _ = RW.premia(5.442835313510759, 0.10098782425765215, 3.7667592592592594, delays=(10, 100, 500))
    st = all_settings((10, 100, 500))
    eps = [DAY0 + k * 30_000_000 for k in range(19)]
    a = E.run_day(ev, DAY0, 0.1, 0.10098782425765215, prem, st, qty=0.001, episodes=eps)
    b = F.run_day(ev, DAY0, 0.1, 0.10098782425765215, prem, st, qty=0.001, episodes=eps, lo=lo, size=size)
    assert same(a, b) == 0.0
