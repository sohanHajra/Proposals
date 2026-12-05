"""Parameters, the exact dynamic program (10)-(11) and Corollary 1."""

import json
import math
from pathlib import Path

import numpy as np
from numba import njit

HERE = Path(__file__).resolve().parent


def load_config(path=HERE / "config.json"):
    cfg = json.loads(Path(path).read_text())
    p = cfg["parameters"]
    p["mu"] = p["mu_per_minute"] / 60.0
    # the paper gives sigma per day; per second assumes a 6.5 hour session
    p["sigma"] = p["sigma_daily"] / math.sqrt(p["trading_day_seconds"])
    p["hbar"] = p["delta"] * (1.0 - math.exp(-p["mu"] * p["T"]))
    return cfg, p


def corollary1(dt, delta, sigma):
    dt = np.asarray(dt, dtype=float)
    return sigma * np.sqrt(dt) / delta * np.sqrt(np.log(delta**2 / (2 * np.pi * sigma**2 * dt)))


@njit(cache=True)
def _Phi(x):
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


@njit(cache=True)
def _phi(x):
    return math.exp(-0.5 * x * x) / math.sqrt(2.0 * math.pi)


@njit(cache=True)
def _rhs(u, h1, s, delta, p):
    a = u / s
    b = (u - delta) / s
    return (p * (u * (_Phi(a) - _Phi(b)) + s * (_phi(a) - _phi(b)))
            + h1 * ((1.0 - p) * _Phi(a) + p * _Phi(b)))


@njit(cache=True)
def _argmax(h1, s, delta, p):
    # coarse grid, then golden section around the best point
    lo, hi = delta - 15.0 * s, delta + 3.0 * s
    m = 721
    best, bu = -1e300, lo
    step = (hi - lo) / (m - 1)
    for k in range(m):
        uu = lo + k * step
        v = _rhs(uu, h1, s, delta, p)
        if v > best:
            best, bu = v, uu
    a, b = bu - step, bu + step
    g = (math.sqrt(5.0) - 1.0) / 2.0
    x1, x2 = b - g * (b - a), a + g * (b - a)
    f1, f2 = _rhs(x1, h1, s, delta, p), _rhs(x2, h1, s, delta, p)
    for _ in range(80):
        if f1 < f2:
            a, x1, f1 = x1, x2, f2
            x2 = a + g * (b - a)
            f2 = _rhs(x2, h1, s, delta, p)
        else:
            b, x2, f2 = x2, x1, f1
            x1 = b - g * (b - a)
            f1 = _rhs(x1, h1, s, delta, p)
    uu = 0.5 * (a + b)
    return uu, _rhs(uu, h1, s, delta, p)


@njit(cache=True)
def dp(n, dt, delta, mu, sigma):
    """Backward induction of (10) with h_{n-1} = 0. Returns h_0..h_{n-1} and u_0..u_{n-2}."""
    s = sigma * math.sqrt(dt)
    p = mu * dt
    h = np.zeros(n)
    u = np.zeros(max(n - 1, 0))
    for i in range(n - 2, -1, -1):
        u[i], h[i] = _argmax(h[i + 1], s, delta, p)
    return h, u
