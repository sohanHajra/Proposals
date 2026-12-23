import json
import math
from pathlib import Path

import numpy as np
import pytest

from msdp import core

DP_JSON = Path(__file__).resolve().parents[2] / "model-check" / "results" / "dp.json"
GS = dict(sigma=1.92 / math.sqrt(23400), delta=0.058, mu=12.03 / 60, T=10.0)


@pytest.fixture(scope="module")
def stored():
    return json.loads(DP_JSON.read_text())


@pytest.mark.parametrize("ms", [1, 100, 500])
def test_model_check_values(stored, ms):
    sol = core.solve(dt=ms / 1000, **GS)
    assert sol.lc["section3"] == pytest.approx(stored["literal"][str(ms)], rel=1e-12)
    assert sol.lc["figure6"] == pytest.approx(stored["one_more_slot"][str(ms)], rel=1e-12)
    assert core.closed_form_lc(sol.r) == pytest.approx(stored["corollary1"][str(ms)], rel=1e-12)
    assert sol.shading["section3"][-1] == stored["shading_last"][str(ms)]


def test_one_run_gives_both_countings():
    dt = 0.05
    n = round(GS["T"] / dt)
    h, u = core.dp(n, dt, GS["delta"], GS["mu"], GS["sigma"])
    sol = core.solve(dt=dt, **GS)
    assert sol.h0["section3"] == h[0]
    assert np.array_equal(sol.premia["section3"], u)


def test_policy_value_matches_dp():
    sol = core.solve(dt=0.1, **GS)
    v = core.policy_value(sol.premia["section3"], 0.1, GS["delta"], GS["mu"], GS["sigma"])
    assert v == pytest.approx(sol.h0["section3"], abs=1e-15)


@pytest.mark.parametrize("bad", [
    dict(sigma=-1.0), dict(sigma=0.0), dict(delta=0.0), dict(delta=-0.1), dict(mu=0.0), dict(mu=-1.0),
    dict(dt=0.0), dict(dt=-0.001), dict(dt=11.0), dict(dt=0.003), dict(mu=3.0, dt=0.5),
    dict(sigma=float("nan")), dict(delta=float("inf")), dict(mu=float("nan")), dict(dt=float("nan")),
    dict(T=float("inf")), dict(sigma="0.01"), dict(dt=True),
])
def test_refuses_bad_inputs(bad):
    args = dict(GS, dt=0.1)
    args.update(bad)
    name = next(iter(bad))
    with pytest.raises(ValueError, match=name):
        core.lc(**args)


def test_refuses_unknown_counting():
    with pytest.raises(ValueError, match="counting"):
        core.lc(dt=0.1, counting="figure7", **GS)


def test_whole_horizon_is_a_market_order():
    assert core.lc(dt=GS["T"], **dict(GS, mu=0.05)) == 1.0


def test_closed_form_domain():
    edge = 1 / math.sqrt(2 * math.pi)
    assert math.isnan(core.closed_form_lc(edge)) and math.isnan(core.closed_form_slope(edge))
    assert math.isnan(core.closed_form_lc(2.0))
    assert math.isfinite(core.closed_form_lc(edge * 0.999)) and math.isfinite(core.closed_form_slope(0.1))
    with pytest.raises(ValueError):
        core.closed_form_lc(0.0)


def test_groups_are_what_lc_depends_on():
    a = core.solve(dt=0.1, **GS)
    g = core.solve_groups(a.r, a.mu_dt, a.n)
    for c in core.COUNTINGS:
        assert g.lc[c] == pytest.approx(a.lc[c], abs=1e-12)


def test_same_answer_twice():
    a, b = core.solve(dt=0.01, **GS), core.solve(dt=0.01, **GS)
    assert a.lc == b.lc and np.array_equal(a.premia["figure6"], b.premia["figure6"])
