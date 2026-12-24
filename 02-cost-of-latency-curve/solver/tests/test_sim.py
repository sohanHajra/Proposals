import math

from msdp import core
from msdp.sim import simulate

GS = dict(sigma=1.92 / math.sqrt(23400), delta=0.058, mu=12.03 / 60)


def _run(seed, paths, k_b=0.0):
    sol = core.solve(dt=0.5, T=10.0, **GS)
    return sol, simulate(seed, paths, sol.premia["section3"], 0.5, GS["delta"], GS["mu"], GS["sigma"],
                         sol.hbar, k_b=k_b)


def test_seeded():
    assert _run(7, 20_000)[1] == _run(7, 20_000)[1]


def test_same_policy_twice_has_no_gap():
    sol, out = _run(3, 20_000)
    assert out["b_minus_a"] == (0.0, 0.0)
    assert out["a_plain"] == out["b_plain"]


def test_roughly_right():
    sol, out = _run(11, 50_000)
    for key in ("a_plain", "a_cv"):
        m, se = out[key]
        assert abs(m - sol.lc["section3"]) < 5 * se


def test_poisson_seeded_and_close():
    from msdp import arrivals
    sol = arrivals.solve(dt=0.5, T=10.0, arrivals="poisson", **GS)
    run = lambda: simulate(5, 50_000, sol.premia["section3"], 0.5, GS["delta"], GS["mu"], GS["sigma"], sol.hbar,
                           arrivals="poisson")
    out = run()
    assert out == run()
    m, se = out["a_cv"]
    assert abs(m - sol.lc["section3"]) < 5 * se


def test_unknown_arrivals():
    import pytest
    with pytest.raises(ValueError, match="arrivals"):
        _run_args = core.solve(dt=0.5, T=10.0, **GS)
        simulate(1, 10, _run_args.premia["section3"], 0.5, GS["delta"], GS["mu"], GS["sigma"], 1.0, arrivals="x")
