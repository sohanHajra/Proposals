"""Model LC for many symbol days at one delay, the way the replay asks for it.

rule "A" (primary): buyer chance 1 - exp(-mu dt) in every slot. From the table while that chance
fits in it (p * n <= n/2, so mu dt up to about ln 2), solved directly above that or outside the grid.
rule "mu_dt" (secondary): Section 3's mu dt per slot, only where mu dt < 1; NaN elsewhere.
"""

import math

import numpy as np

from . import arrivals, core

RULES = ("A", "mu_dt")
PRIMARY = "A"
_ARRIVALS = {"A": "poisson", "mu_dt": "per_slot"}


def _in_box(tab, r, chance, n):
    if tab is None or n not in tab.box:
        return np.zeros(r.shape, dtype=bool)
    x0, x1, y0, y1 = tab.box[n]
    x, y = np.log(r), np.log(chance * n)
    return (x >= x0) & (x <= x1) & (y >= y0) & (y <= y1)


def model_lc(sigma, delta, mu, dt, T, counting="section3", rule=PRIMARY, tab=None):
    """Arrays of sigma, delta, mu at one dt and T. Returns (lc, how), how is "table", "direct" or "outside"."""
    if rule not in RULES:
        raise ValueError(f"rule must be one of {RULES}, got {rule!r}")
    core._counting(counting)
    n = core.slots(1.0, 1.0, 1e-300, dt, T)
    sigma, delta, mu = np.broadcast_arrays(*(np.atleast_1d(np.asarray(v, dtype=float)) for v in (sigma, delta, mu)))
    for k, v in (("sigma", sigma), ("delta", delta), ("mu", mu)):
        if np.any(~np.isfinite(v)) or np.any(v <= 0):
            raise ValueError(f"{k} must be positive and finite")
    r = sigma * math.sqrt(dt) / delta
    mu_dt = mu * dt
    out = np.full(r.shape, np.nan)
    how = np.full(r.shape, "outside", dtype=object)

    if rule == "A":
        chance = -np.expm1(-mu_dt)
        ok = np.ones(r.shape, dtype=bool)
    else:
        chance = mu_dt
        ok = mu_dt < 1.0
    tabbed = ok & _in_box(tab, r, np.where(ok, chance, 1.0), n)
    if np.any(tabbed):
        if rule == "A":
            out[tabbed] = arrivals.lc_from_table(tab, r[tabbed], mu_dt[tabbed], n, counting)
        else:
            out[tabbed] = tab.lc_groups(r[tabbed], mu_dt[tabbed], n, counting)
        how[tabbed] = "table"
    for i in np.flatnonzero(ok & ~tabbed):
        sol = arrivals.solve(sigma[i], delta[i], mu[i], dt, T, arrivals=_ARRIVALS[rule])
        out[i] = sol.lc[counting]
        how[i] = "direct"
    return out, how
