import math

import numpy as np
import pytest

from msdp import arrivals, core, tick

GS = dict(sigma=1.92 / math.sqrt(23400), delta=0.058, mu=12.03 / 60)
T = 10.0


@pytest.mark.parametrize("lam_dt", [1e-4, 0.3, 1.74, 25.0])
@pytest.mark.parametrize("jumps", [tick.ONE_STEP, {1: 2.0, 3: 1.0, 7: 0.5}])
def test_increment_is_a_symmetric_law_with_the_right_variance(lam_dt, jumps):
    kmin, pmf = tick.increment(lam_dt, jumps)
    k = kmin + np.arange(pmf.size)
    assert pmf.sum() == pytest.approx(1.0, abs=1e-12)
    assert kmin == -(k[-1]) and np.allclose(pmf, pmf[::-1], atol=1e-15)
    ks, w = np.array(list(jumps)), np.array(list(jumps.values()))
    ej2 = float((w / w.sum()) @ ks**2)
    assert (pmf @ k**2) == pytest.approx(lam_dt * ej2, rel=1e-9)


def test_no_jumps_is_the_sigma_zero_value_under_rule_a():
    for ms in (1, 100, 500):
        dt = ms / 1000
        sol = tick.solve(0.01, GS["delta"], GS["mu"], 0.0, dt, T, slots="net")
        for c in core.COUNTINGS:
            assert sol.lc[c] == pytest.approx(arrivals.lc0(GS["mu"] * dt, sol.n, c, "poisson"), abs=1e-12)


def test_many_small_jumps_approach_the_brownian_lc():
    dt = 0.5
    b = arrivals.solve(dt=dt, T=T, arrivals="poisson", **GS).lc["section3"]
    gaps = [abs(tick.lc(GS["sigma"] / math.sqrt(x / dt), GS["delta"], GS["mu"], x / dt, dt, T, slots="net") - b)
            for x in (10, 1000, 10000)]
    assert gaps[0] > gaps[1] > gaps[2] and gaps[2] < 0.002


def test_lc_goes_to_zero_with_the_delay_when_jumps_are_small():
    lc = [tick.lc(0.008, 0.01, 3.8, 3.5, ms / 1000, T, slots="net") for ms in (1, 0.1, 0.01)]
    assert lc[0] > lc[1] > lc[2] > 0 and lc[2] < 1e-3
    assert np.polyfit(np.log([1, 0.1, 0.01]), np.log(lc), 1)[0] == pytest.approx(1.0, abs=0.05)


def test_value_without_latency_follows_d5():
    q = tick.cross_chance(0.001, 0.01, {1: 1.0, 40: 1.0})
    assert q == pytest.approx(0.25)
    assert tick.hbar(0.01, 2.0, 3.0, q, T) == pytest.approx(0.01 * 2 / 2.75 * (1 - math.exp(-27.5)))
    assert tick.hbar(0.01, 2.0, 3.0, 0.0, T) == pytest.approx(core.hbar(0.01, 2.0, T))


def test_any_mu_dt_is_solved():
    for x in (0.5, math.log(2), 1.0, 1.88, 4.0):
        sol = tick.solve(0.008, 0.01, x / 0.5, 3.5, 0.5, T, slots="net")
        assert all(0.0 <= v <= 1.0 for v in sol.lc.values())


def test_candidates_beat_a_fine_grid():
    g = np.random.default_rng(1)
    for _ in range(25):
        h, lam_dt, p, h1 = g.uniform(0.05, 5), g.uniform(0.01, 5), g.uniform(0.01, 0.9), g.uniform(0, 1)
        kmin, pmf = tick.increment(lam_dt)
        u, A, B, C = tick.candidates(kmin, pmf, h, 1.0)
        best = max(h1, 0.0, float(np.max(p * A + h1 * (B - p * C))))
        x = (kmin + np.arange(pmf.size)) * h
        grid = np.linspace(x[0] - 2, x[-1] + 3, 4001)
        y = grid[:, None] - x[None, :]
        buy = (y > 0) & (y <= 1.0)
        v = p * (pmf * np.where(buy, y, 0)).sum(1) + h1 * ((pmf * (y > 0)).sum(1) - p * (pmf * buy).sum(1))
        assert v.max() <= best + 1e-12


def test_policy_value_of_the_best_premia_is_h0():
    sol = tick.solve(0.01, 0.01, 0.12, 3.5, 0.5, T, slots="net")
    for c in core.COUNTINGS:
        assert tick.policy_value(sol.premia[c], 0.01, 0.01, 0.12, 3.5, 0.5, slots="net") == pytest.approx(sol.h0[c], rel=1e-12)


def test_brownian_premia_do_no_better_than_the_best_ones():
    s, d, mu = 0.004, 0.01, 1.0
    for c in core.COUNTINGS:
        best = tick.lc(0.006, d, mu, 2.0, 0.1, T, c, slots="net")
        assert tick.brownian_policy_lc(s, 0.006, d, mu, 2.0, 0.1, T, c, slots="net") >= best - 1e-12


@pytest.mark.parametrize("bad", [dict(lam=-1.0), dict(h=0.0), dict(delta=-0.01), dict(dt=0.3)])
def test_bad_inputs_are_refused(bad):
    args = dict(h=0.01, delta=0.01, mu=1.0, lam=1.0, dt=0.1, T=T, slots="net")
    args.update(bad)
    with pytest.raises(ValueError):
        tick.solve(**args)


def test_slot_model_must_be_named():
    for f, args in ((tick.solve, (0.01, 0.01, 1.0, 1.0, 0.1, T)), (tick.lc, (0.01, 0.01, 1.0, 1.0, 0.1, T)),
                    (tick.policy_value, ([0.01], 0.01, 0.01, 1.0, 1.0, 0.1)),
                    (tick.slot_terms_at, ([0.01], 0.01, 0.01, 1.0, 1.0, 0.1)),
                    (tick.brownian_policy_lc, (0.004, 0.01, 0.01, 1.0, 1.0, 0.1, T))):
        with pytest.raises(TypeError):
            f(*args)


def test_jump_law_must_be_given_on_positive_sizes():
    with pytest.raises(ValueError):
        tick.increment(1.0, {0: 1.0})
