"""The chance of a buyer in a slot, as an explicit choice.

per_slot: mu*dt, as in Section 3 (p. 1076); refused at or above 1. This is what core.solve does.
poisson: 1 - exp(-mu*dt), the chance of at least one arrival of a Poisson process at rate mu (p. 1074).
per_slot_below_1: mu*dt below 1, 1 - exp(-mu*dt) from 1 on.

hbar stays delta * (1 - exp(-mu*T)) under every rule. core.py is left alone because the cache carries its hash.
"""

import math

from . import core

RULES = ("per_slot", "poisson", "per_slot_below_1")


def _rule(arrivals):
    if arrivals not in RULES:
        raise ValueError(f"arrivals must be one of {RULES}, got {arrivals!r}")
    return arrivals


def buyer_chance(mu, dt, arrivals="per_slot"):
    x = mu * dt
    if _rule(arrivals) == "per_slot" or (arrivals == "per_slot_below_1" and x < 1.0):
        if x >= 1.0:
            raise ValueError(f"mu*dt = {x} is not a probability; the model needs dt < 1/mu (p. 1076)")
        return x
    return -math.expm1(-x)


def solve(sigma, delta, mu, dt, T, arrivals="per_slot", **search):
    if _rule(arrivals) == "per_slot":
        return core.solve(sigma, delta, mu, dt, T, **search)
    mu = core._number("mu", mu)
    if mu <= 0.0:
        raise ValueError(f"mu must be positive, got {mu}")
    dt = core._number("dt", dt)
    if dt <= 0.0:
        raise ValueError(f"dt must be positive, got {dt}")
    p = buyer_chance(mu, dt, arrivals)
    if p >= 1.0:
        raise ValueError(f"mu*dt = {mu * dt} makes the buyer chance 1 in floating point")
    # core.dp only takes a rate, so hand it the rate whose mu*dt is p
    n = core.slots(sigma, delta, p / dt, dt, T)
    sigma, delta, T = float(sigma), float(delta), float(T)
    h, u = core.dp(n + 1, dt, delta, p / dt, sigma, **search)
    hb = core.hbar(delta, mu, T)
    s = sigma * math.sqrt(dt)
    h0 = {"section3": float(h[1]), "figure6": float(h[0])}
    premia = {"section3": u[1:].copy(), "figure6": u.copy()}
    sol = core.Solution(
        n=n, r=s / delta, mu_dt=mu * dt, hbar=hb, h0=h0,
        lc={k: 1.0 - v / hb for k, v in h0.items()},
        premia=premia, shading={k: (delta - v) / s for k, v in premia.items()},
    )
    sol.p = p
    return sol


def solve_groups(r, mu_dt, n, arrivals="per_slot", **search):
    return solve(r, 1.0, mu_dt, 1.0, float(n), arrivals, **search)


def lc0(mu_dt, n, counting="section3", arrivals="per_slot"):
    """LC as sigma goes to zero under a rule."""
    m = n - 1 if core._counting(counting) == "section3" else n
    p = buyer_chance(mu_dt, 1.0, arrivals)
    return (math.exp(m * math.log1p(-p)) - math.exp(-mu_dt * n)) / -math.expm1(-mu_dt * n)


def lc_from_table(tab, r, mu_dt, n, counting="section3"):
    """Poisson LC read off a table built under per_slot. The programme only sees p, so look up at p and rescale hbar."""
    import numpy as np
    mu_dt = np.asarray(mu_dt, dtype=float)
    p = -np.expm1(-mu_dt)
    lc = tab.lc_groups(r, p, n, counting)
    h0 = (1.0 - lc) * -np.expm1(-p * n)
    return 1.0 - h0 / -np.expm1(-mu_dt * n)
