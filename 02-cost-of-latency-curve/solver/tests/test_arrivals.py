import math

import numpy as np
import pytest

from msdp import arrivals, core

GS = dict(sigma=1.92 / math.sqrt(23400), delta=0.058, mu=12.03 / 60, T=10.0)


@pytest.mark.parametrize("ms", [1, 50, 500])
def test_default_is_core(ms):
    a, b = arrivals.solve(dt=ms / 1000, **GS), core.solve(dt=ms / 1000, **GS)
    assert a.lc == b.lc and a.h0 == b.h0
    for c in core.COUNTINGS:
        assert np.array_equal(a.premia[c], b.premia[c])


def test_chances():
    assert arrivals.buyer_chance(0.2, 0.5) == 0.1
    assert arrivals.buyer_chance(0.2, 0.5, "poisson") == -math.expm1(-0.1)
    assert arrivals.buyer_chance(0.2, 0.5, "per_slot_below_1") == 0.1
    assert arrivals.buyer_chance(3.0, 0.5, "per_slot_below_1") == -math.expm1(-1.5)
    with pytest.raises(ValueError, match="mu"):
        arrivals.buyer_chance(3.0, 0.5)


def test_poisson_takes_mu_dt_above_1():
    sol = arrivals.solve(dt=0.5, arrivals="poisson", **dict(GS, mu=3.0))
    assert sol.p == pytest.approx(1 - math.exp(-1.5), rel=1e-15)
    assert sol.hbar == pytest.approx(GS["delta"] * (1 - math.exp(-30.0)), rel=1e-15)
    assert all(0 < v < 1 for v in sol.lc.values())


def test_poisson_is_per_slot_at_p_with_hbar_rescaled():
    mu_dt, n, r = 0.3, 40, 0.2
    a = arrivals.solve_groups(r, mu_dt, n, "poisson")
    p = -math.expm1(-mu_dt)
    b = core.solve_groups(r, p, n)
    for c in core.COUNTINGS:
        h_b = (1 - b.lc[c]) * b.hbar
        assert a.h0[c] == pytest.approx(h_b, rel=1e-13)


def test_no_buyer_chance_matches_definition_1():
    mu, dt, n = 1.7, 0.25, 200
    p = arrivals.buyer_chance(mu, dt, "poisson")
    assert math.exp(n * math.log1p(-p)) == pytest.approx(math.exp(-mu * dt * n), rel=1e-12)


def test_lc0_under_poisson():
    assert arrivals.lc0(0.4, 20, "figure6", "poisson") == pytest.approx(0.0, abs=1e-15)
    v = arrivals.lc0(0.4, 20, "section3", "poisson")
    assert v == pytest.approx(math.exp(-8.0) * math.expm1(0.4) / -math.expm1(-8.0), rel=1e-12)


@pytest.mark.parametrize("bad", [dict(mu=0.0), dict(mu=float("nan")), dict(dt=0.0), dict(sigma=-1.0),
                                 dict(dt=0.003), dict(mu=500.0)])
def test_refuses_bad_inputs(bad):
    args = dict(GS, dt=0.1)
    args.update(bad)
    name = "mu" if "mu" in bad else next(iter(bad))
    with pytest.raises(ValueError, match=name):
        arrivals.solve(arrivals="poisson", **args)


def test_refuses_unknown_rule():
    with pytest.raises(ValueError, match="arrivals"):
        arrivals.solve(dt=0.1, arrivals="bernoulli", **GS)
