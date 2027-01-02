import itertools
import math

import numpy as np
import pytest

from msdp import tick

T = 10.0


def poisson(m, n):
    return math.exp(-m) * m**n / math.factorial(n)


def steps(jumps):
    ks, w = tick._law(jumps)
    return [(int(k), 0.5 * x) for k, x in zip(ks, w)] + [(-int(k), 0.5 * x) for k, x in zip(ks, w)]


def brute_fp(u, h, delta, lam_dt, jumps, nmax=7):
    A = B = C = 0.0
    for n in range(nmax + 1):
        for seq in itertools.product(steps(jumps), repeat=n):
            pr = poisson(lam_dt, n) * math.prod(w for _, w in seq)
            path = np.cumsum([0] + [k for k, _ in seq]) * h
            if path.max() >= u - 1e-12:
                continue
            B += pr
            y = u - path[-1]
            if 0 < y <= delta + 1e-12:
                A += pr * y
                C += pr
    return A, B, C


def brute_path(u, h, delta, lam, mu, dt, jumps, nmax=7):
    rate = lam + mu
    R = S = 0.0
    if u <= 1e-12:
        return R, S
    ev = [(k, lam / rate * w) for k, w in steps(jumps)] + [(None, mu / rate)]
    for n in range(nmax + 1):
        for seq in itertools.product(ev, repeat=n):
            pr = poisson(rate * dt, n) * math.prod(w for _, w in seq)
            x, done = 0.0, False
            for k, _ in seq:
                if k is None:
                    if 0 < u - x <= delta + 1e-12:
                        R += pr * (u - x)
                        done = True
                        break
                else:
                    x += k * h
                    if x >= u - 1e-12:
                        done = True
                        break
            if not done:
                S += pr
    return R, S


@pytest.mark.parametrize("h,jumps", [(0.4, {1: 1.0}), (0.4, {1: 2.0, 2: 1.0}), (0.5, {1: 1.0})])
def test_first_passage_terms_match_enumerating_paths(h, jumps):
    delta, mu, lam, dt = 1.0, 2.0, 3.0, 0.08
    u, A, B, C = tick.candidates_slots(h, delta, mu, lam, dt, jumps, "first_passage")
    for i in range(u.size):
        a, b, c = brute_fp(u[i], h, delta, lam * dt, jumps)
        assert (A[i], B[i], C[i]) == pytest.approx((a, b, c), abs=1e-7)


@pytest.mark.parametrize("h,jumps", [(0.4, {1: 1.0}), (0.4, {1: 2.0, 2: 1.0}), (0.5, {1: 1.0})])
def test_path_terms_match_enumerating_events(h, jumps):
    delta, mu, lam, dt = 1.0, 2.0, 3.0, 0.06
    p = -math.expm1(-mu * dt)
    u, A, B, C = tick.candidates_slots(h, delta, mu, lam, dt, jumps, "path")
    assert np.all(C == 0)
    for i in range(u.size):
        r, s = brute_path(u[i], h, delta, lam, mu, dt, jumps)
        assert (p * A[i], B[i]) == pytest.approx((r, s), abs=1e-7)


def test_one_jump_law():
    u, A, B, C = tick.candidates_slots(0.4, 1.0, 2.0, 3.0, 0.1, {1: 1.0}, "one_jump")
    a, b, c = brute_fp(u[2], 0.4, 1.0, 0.0, {1: 1.0})
    stay = math.exp(-0.3)
    # u = 0.4 (m = 1): up jump fills at the bid, no jump or down jump can meet a buyer
    assert u[2] == pytest.approx(0.4)
    assert B[2] == pytest.approx(stay + (1 - stay) / 2)
    assert C[2] == pytest.approx(stay + (1 - stay) / 2)
    assert A[2] == pytest.approx(stay * 0.4 + (1 - stay) / 2 * 0.8)


def test_without_jumps_every_slot_model_is_the_same():
    want = tick.solve(0.01, 0.058, 0.2, 0.0, 0.1, T, slots="net").lc
    for s in tick.SLOTS:
        got = tick.solve(0.01, 0.058, 0.2, 0.0, 0.1, T, slots=s).lc
        assert got == pytest.approx(want, abs=1e-12)


@pytest.mark.parametrize("hd,lam,mu,dt", [(30.0, 3.5, 0.12, 0.25), (0.8, 3.5, 3.8, 0.5), (1.0, 20.0, 0.1, 0.1)])
def test_first_passage_is_never_worth_more_than_net(hd, lam, mu, dt):
    net = tick.solve(hd * 0.01, 0.01, mu, lam, dt, T, slots="net").h0
    fp = tick.solve(hd * 0.01, 0.01, mu, lam, dt, T, slots="first_passage").h0
    for c in net:
        assert fp[c] <= net[c] + 1e-15


def test_unknown_slot_model_is_refused():
    with pytest.raises(ValueError):
        tick.solve(0.01, 0.01, 1.0, 1.0, 0.1, T, slots="end")


@pytest.mark.parametrize("slots", ["first_passage", "path", "one_jump", "net"])
def test_terms_at_any_price_agree_with_the_candidates(slots):
    h, delta, mu, lam, dt, jumps = 0.4, 1.0, 2.0, 3.0, 0.08, {1: 2.0, 2: 1.0}
    u, A, B, C = tick.candidates_slots(h, delta, mu, lam, dt, jumps, slots)
    a, b, c = tick.slot_terms_at(u, h, delta, mu, lam, dt, jumps, slots=slots)
    for x, y in ((A, a), (B, b), (C, c)):
        assert np.max(np.abs(x - y)) < 1e-12


@pytest.mark.parametrize("slots", ["first_passage", "path"])
def test_terms_at_any_price_match_enumeration(slots):
    h, delta, mu, lam, dt, jumps = 0.4, 1.0, 2.0, 3.0, 0.06, {1: 1.0}
    p = -math.expm1(-mu * dt)
    for u in (-0.1, 0.13, 0.55, 0.9, 1.31, 1.77):
        a, b, c = (x[0] for x in tick.slot_terms_at([u], h, delta, mu, lam, dt, jumps, slots=slots))
        if slots == "first_passage":
            assert (a, b, c) == pytest.approx(brute_fp(u, h, delta, lam * dt, jumps), abs=1e-7)
        else:
            assert (p * a, b) == pytest.approx(brute_path(u, h, delta, lam, mu, dt, jumps), abs=1e-7)


@pytest.mark.parametrize("slots", ["first_passage", "path", "one_jump"])
def test_policy_value_of_the_optimal_premia_is_h0(slots):
    sol = tick.solve(0.3, 1.0, 2.0, 3.0, 0.25, 3.0, {1: 1.0, 4: 0.5}, slots=slots)
    v = tick.policy_value(sol.premia["figure6"], 0.3, 1.0, 2.0, 3.0, 0.25, {1: 1.0, 4: 0.5}, slots=slots)
    assert v == pytest.approx(sol.h0["figure6"], rel=1e-10)


@pytest.mark.parametrize("slots", ["first_passage", "path"])
def test_candidates_beat_a_grid_of_prices(slots):
    h, delta, mu, lam, dt, jumps = 0.35, 1.0, 1.5, 4.0, 0.2, {1: 1.0, 3: 0.5}
    p = -math.expm1(-mu * dt)
    u, A, B, C = tick.candidates_slots(h, delta, mu, lam, dt, jumps, slots)
    grid = np.linspace(-1.0, u.max() + 1.0, 801 if slots == "path" else 4001)
    a, b, c = tick.slot_terms_at(grid, h, delta, mu, lam, dt, jumps, slots=slots)
    for h1 in (0.0, 0.3, 0.9):
        best = max(h1, float(np.max(p * A + h1 * (B - p * C))))
        assert float(np.max(p * a + h1 * (b - p * c))) <= best + 1e-12
