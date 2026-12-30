import json
import math
import sys
from decimal import Decimal
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "solver"))
import model_books as MB  # noqa: E402
import real_day as RD  # noqa: E402
import recovery as R  # noqa: E402
import units as U  # noqa: E402

RESULTS = HERE.parent / "results" / "replay"
VALUES = HERE.parent / "data" / "recovery_values"


@pytest.mark.parametrize("mid,min_qty,step,notional,want,binds", [
    (114_000.0, "0.001", "0.001", "50", "0.001", False),
    (20_000.0, "0.001", "0.001", "50", "0.003", True),
    (0.3, "1", "1", "5", "17", True),
    (0.5, "1", "1", "5", "10", True),
    (650.0, "0.01", "0.01", "5", "0.01", False),
    (400.0, "0.01", "0.01", "5", "0.02", True),
    (1000.0, "0.01", "0.01", "5", "0.01", False),
])
def test_unit_is_the_smallest_order_binance_takes(mid, min_qty, step, notional, want, binds):
    q, b = U.unit(mid, min_qty, step, notional)
    assert q == Decimal(want) and b == binds


@pytest.mark.skipif(not list(RESULTS.glob("units_*.json")), reason="no units files yet")
def test_units_files_hold_the_smallest_accepted_order():
    for f in RESULTS.glob("units_*.json"):
        u = json.loads(f.read_text())["units"]
        for s, r in u.items():
            q, step, mq, nt = (Decimal(r[k]) for k in ("unit", "step", "min_qty", "min_notional"))
            mid = Decimal(repr(r["mid"]))
            assert q % step == 0, s
            assert q >= mq and q * mid >= nt, s
            assert q - step < mq or (q - step) * mid < nt, s
            assert r["notional_binds"] == (nt / mid > mq), s


def recovery_feed(point, d, n_eps):
    _, sigma, mu, _ = R.POINTS[point]
    dt = d * 1000
    n = int(round(R.T * 1000 / d))
    eps = [R.T0 + e * R.SPACING_US for e in range(n_eps)]
    cols = []
    for e in range(n_eps):
        rng = np.random.default_rng(np.random.SeedSequence([R.SEED, point, d, e]))
        cols.append(MB.episode_arrays(rng, eps[e], dt, n + 1, sigma, R.DELTA, mu, R.DELTA / 1000, R.START,
                                      eps[e] + R.T * 1e6 + dt))
    ev = MB.sort_events({k: np.concatenate([c[k] for c in cols]) for k in cols[0]})
    return ev, eps, sigma, mu


@pytest.mark.skipif(not (VALUES / "goldman_100ms.npz").exists(), reason="needs the recovery values")
@pytest.mark.parametrize("point,d,n_eps", [(0, 100, 400), (3, 500, 400), (4, 10, 60)])
def test_runner_gives_the_recovery_values_on_simulated_books(point, d, n_eps):
    ev, eps, sigma, mu = recovery_feed(point, d, n_eps)
    prem, model = RD.premia(sigma, R.DELTA, mu)
    res, run = RD.replay([(ev, True, np.array([R.START]))], RD.settings(), prem, R.DELTA / 1000, R.DELTA, eps, 1.0)
    saved = np.load(VALUES / f"{R.POINTS[point][0]}_{d}ms.npz")
    keys = list(saved["keys"])
    for k in ("cross", "zero/front", f"{d}ms/front/walk/section3", f"{d}ms/front/limit/section3"):
        a = np.asarray(res["values"][k])
        b = saved["values"][keys.index(k)][:n_eps]
        assert np.array_equal(a, b), k
    cell = json.loads((HERE.parent / "results" / "recovery" / f"{R.POINTS[point][0]}_{d}ms.json").read_text())
    assert model[d]["lc_section3"] == cell["lc"][f"{d}ms/front/walk/section3"]["model"]


def test_lc_is_taken_against_zero_latency_under_the_same_rules():
    assert RD.zero_key("100ms/random/walk/section3/bid_through") == "zero/random/bid_through"
    assert RD.zero_key("reprice/10ms/back") == "zero/back"
    nan = math.nan
    vals = {"cross": [0.0, 0.0, nan], "zero/front": [2.0, 4.0, 1.0], "10ms/front/walk/section3": [1.0, 1.0, 1.0]}
    _, lcs = RD.measure(vals, list(vals))
    x = lcs["10ms/front/walk/section3"]
    assert x["episodes_used"] == 2 and x["lc"] == pytest.approx((3.0 - 1.0) / 3.0)


def test_settings_cover_both_fill_rules_and_the_repricing_arm():
    keys = [s.key() for s in RD.settings()]
    assert len(keys) == len(set(keys)) == 1 + 2 * (3 + 6 * 3 * 2 + 6 * 3)
    assert "500ms/back/limit/section3/bid_through" in keys and "reprice/1ms/random/bid_through" in keys


def test_opening_touch_takes_updates_that_share_the_snapshot_timestamp():
    ts = np.array([5, 5, 5, 5, 5, 5, 6])
    snap = np.array([True, True, True, True, False, False, False])
    side = np.array([0, 0, 1, 1, 1, 0, 0])
    px = np.array([100, 99, 102, 103, 102, 101, 104])
    amt = np.array([1.0, 1.0, 1.0, 1.0, 0.0, 2.0, 1.0])
    assert U.touch_after_first(ts, snap, side, px, amt) == (5, 101, 103)
