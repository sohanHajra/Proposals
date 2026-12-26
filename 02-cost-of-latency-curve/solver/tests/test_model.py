import json
import math
from pathlib import Path

import numpy as np
import pytest

from msdp import arrivals, core, model, table

HERE = Path(__file__).resolve().parents[1]
DP_JSON = HERE.parent / "model-check" / "results" / "dp.json"
TABLE = HERE / "results" / "table" / "lc_table"
GS = dict(sigma=1.92 / math.sqrt(23400), delta=0.058, mu=12.03 / 60, T=10.0)
T = 10.0
MS = (1, 10, 50, 100, 250, 500)


@pytest.fixture(scope="module")
def tab():
    return table.Table(TABLE)


def test_default_is_rule_a_section3():
    lc, how = model.model_lc(dt=0.5, **GS)
    sol = arrivals.solve(dt=0.5, arrivals="poisson", **GS)
    assert how[0] == "direct" and lc[0] == sol.lc["section3"]


def test_goldman_rule_a_values():
    lc500, _ = model.model_lc(dt=0.5, **GS)
    lc250, _ = model.model_lc(dt=0.25, **GS)
    assert lc500[0] == pytest.approx(0.257, abs=5e-4)
    assert lc250[0] == pytest.approx(0.192, abs=5e-4)


@pytest.mark.parametrize("ms", [1, 100, 500])
def test_model_check_reproduction_on_mu_dt(ms):
    stored = json.loads(DP_JSON.read_text())
    lc, how = model.model_lc(dt=ms / 1000, rule="mu_dt", **GS)
    assert how[0] == "direct"
    assert lc[0] == pytest.approx(stored["literal"][str(ms)], rel=1e-12)
    lc6, _ = model.model_lc(dt=ms / 1000, rule="mu_dt", counting="figure6", **GS)
    assert lc6[0] == pytest.approx(stored["one_more_slot"][str(ms)], rel=1e-12)


def _days(seed, k, ms, mu_dt_hi):
    rng = np.random.default_rng(seed)
    dt = ms / 1000
    delta = np.full(k, 0.01)
    r = np.exp(rng.uniform(math.log(0.01), math.log(5.0), k))
    mu_dt = np.exp(rng.uniform(math.log(0.02), math.log(mu_dt_hi), k))
    return r * delta / math.sqrt(dt), delta, mu_dt / dt, dt


@pytest.mark.parametrize("ms", [100, 250, 500])
@pytest.mark.parametrize("counting", ["section3", "figure6"])
def test_rule_a_table_read_matches_direct(tab, ms, counting):
    sigma, delta, mu, dt = _days(ms, 12, ms, 0.69)
    lc, how = model.model_lc(sigma, delta, mu, dt, T, counting, tab=tab)
    assert np.all(how == "table")
    for i in range(len(lc)):
        d = arrivals.solve(sigma[i], delta[i], mu[i], dt, T, arrivals="poisson").lc[counting]
        assert abs(lc[i] - d) <= max(1e-3 * abs(d), 1e-5)


def test_rule_a_above_ln2_is_solved_directly(tab):
    dt = 0.5
    sigma, delta = np.full(4, 0.004), np.full(4, 0.01)
    mu = np.array([0.6, 0.7, 1.5, 6.0]) / dt
    lc, how = model.model_lc(sigma, delta, mu, dt, T, tab=tab)
    assert list(how) == ["table", "direct", "direct", "direct"]
    for i in (1, 2, 3):
        assert lc[i] == arrivals.solve(sigma[i], delta[i], mu[i], dt, T, arrivals="poisson").lc["section3"]
    assert np.all((lc > 0) & (lc < 1))


def test_rule_a_continuous_across_table_edge(tab):
    dt = 0.5
    p_edge = 0.5
    mu_dt_edge = -math.log1p(-p_edge)
    mu = np.array([mu_dt_edge * (1 - 1e-6), mu_dt_edge * (1 + 1e-6)]) / dt
    lc, how = model.model_lc(np.full(2, 0.004), np.full(2, 0.01), mu, dt, T, tab=tab)
    assert list(how) == ["table", "direct"]
    assert abs(lc[0] - lc[1]) <= 1e-3 * lc[1]


def test_outside_r_grid_goes_direct(tab):
    lc, how = model.model_lc(0.5, 0.0001, 0.2, 0.5, T, tab=tab)
    assert how[0] == "direct" and 0 < lc[0] < 1


def test_mu_dt_rule_leaves_out_cells_at_or_above_1(tab):
    dt = 0.5
    mu = np.array([0.5, 1.0, 3.0]) / dt
    lc, how = model.model_lc(np.full(3, 0.004), np.full(3, 0.01), mu, dt, T, rule="mu_dt", tab=tab)
    assert how[0] == "table" and list(how[1:]) == ["outside", "outside"]
    assert np.isfinite(lc[0]) and np.all(np.isnan(lc[1:]))
    ref = tab.lc_groups(0.004 * math.sqrt(dt) / 0.01, 0.5, 20, "section3")[0]
    assert lc[0] == ref


def test_rules_agree_to_first_order_at_small_mu_dt(tab):
    sigma, delta, mu, dt = _days(7, 10, 10, 0.02)
    a, _ = model.model_lc(sigma, delta, mu, dt, T, tab=tab)
    b, _ = model.model_lc(sigma, delta, mu, dt, T, rule="mu_dt", tab=tab)
    assert np.all(np.abs(a - b) <= 0.02 * b + 1e-4)


def test_no_table_means_direct():
    lc, how = model.model_lc([GS["sigma"]] * 2, GS["delta"], GS["mu"], 0.1, T)
    assert list(how) == ["direct", "direct"] and lc[0] == lc[1]


@pytest.mark.parametrize("bad", [dict(rule="B"), dict(counting="other"), dict(mu=0.0), dict(sigma=-1.0),
                                 dict(delta=float("nan")), dict(dt=0.003)])
def test_refuses_bad_inputs(bad):
    args = dict(GS, dt=0.1)
    args.update(bad)
    with pytest.raises(ValueError):
        model.model_lc(**args)
