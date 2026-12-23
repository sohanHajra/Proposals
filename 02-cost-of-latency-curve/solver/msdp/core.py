"""Moallemi and Sağlam (2013) latency model: the dynamic programme (10) and (11), LC and Corollary 1.

Units: sigma in price per sqrt(second), delta in price, mu per second, dt and T in seconds.
"""

import math
import numbers
from dataclasses import dataclass

import numpy as np
from numba import njit

COUNTINGS = ("section3", "figure6")
R_MAX_CLOSED_FORM = 1.0 / math.sqrt(2.0 * math.pi)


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
def _argmax(h1, s, delta, p, m, klo, khi, iters):
    # coarse grid, then golden section around the best point
    lo, hi = delta - klo * s, delta + khi * s
    width = hi - lo
    best, bu = -1e300, lo
    step = (hi - lo) / (m - 1)
    for _ in range(64):
        kb = -1
        for k in range(m):
            uu = lo + k * step
            v = _rhs(uu, h1, s, delta, p)
            if v > best:
                best, bu, kb = v, uu, k
        if kb != 0 and kb != m - 1:
            break
        # the best grid point is on an end, so look again in a window of the same width around it
        lo = bu - 0.5 * width
        step = width / (m - 1)
    else:
        raise ValueError("no best premium inside 64 search windows")
    # Section 3 also allows never filling (+inf, worth h1) and a market order (-inf, worth 0)
    if h1 > best:
        return math.inf, h1
    if 0.0 > best:
        return -math.inf, 0.0
    a, b = bu - step, bu + step
    g = (math.sqrt(5.0) - 1.0) / 2.0
    x1, x2 = b - g * (b - a), a + g * (b - a)
    f1, f2 = _rhs(x1, h1, s, delta, p), _rhs(x2, h1, s, delta, p)
    for _ in range(iters):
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
def dp(n, dt, delta, mu, sigma, m=721, klo=15.0, khi=3.0, iters=80):
    """Backward induction of (10) with h_{n-1} = 0. Returns h_0..h_{n-1} and u_0..u_{n-2}."""
    s = sigma * math.sqrt(dt)
    p = mu * dt
    h = np.zeros(n)
    u = np.zeros(max(n - 1, 0))
    for i in range(n - 2, -1, -1):
        u[i], h[i] = _argmax(h[i + 1], s, delta, p, m, klo, khi, iters)
    return h, u


@njit(cache=True)
def policy_value(u, dt, delta, mu, sigma):
    """h_0 of the peg u_0..u_{len(u)-1} followed by a market order, from (10) with u held fixed."""
    s = sigma * math.sqrt(dt)
    p = mu * dt
    h = 0.0
    for i in range(u.shape[0] - 1, -1, -1):
        if u[i] == math.inf:
            continue
        h = 0.0 if u[i] == -math.inf else _rhs(u[i], h, s, delta, p)
    return h


def corollary1(dt, delta, sigma):
    dt = np.asarray(dt, dtype=float)
    return sigma * np.sqrt(dt) / delta * np.sqrt(np.log(delta**2 / (2 * np.pi * sigma**2 * dt)))


def _number(name, x):
    if isinstance(x, (bool, np.bool_)) or not isinstance(x, numbers.Real):
        raise ValueError(f"{name} must be a real number, got {x!r}")
    x = float(x)
    if not math.isfinite(x):
        raise ValueError(f"{name} must be finite, got {x}")
    return x


def slots(sigma, delta, mu, dt, T):
    """Checks the inputs and returns n = T/dt."""
    sigma, delta, mu, dt, T = (_number(k, v) for k, v in
                               (("sigma", sigma), ("delta", delta), ("mu", mu), ("dt", dt), ("T", T)))
    for k, v in (("sigma", sigma), ("delta", delta), ("mu", mu), ("dt", dt), ("T", T)):
        if v <= 0.0:
            raise ValueError(f"{k} must be positive, got {v}")
    if dt > T:
        raise ValueError(f"dt = {dt} is longer than the horizon T = {T}")
    n = T / dt
    if abs(n - round(n)) > 1e-9 * max(1.0, n):
        raise ValueError(f"T/dt = {n} is not a whole number of slots")
    if mu * dt >= 1.0:
        raise ValueError(f"mu*dt = {mu * dt} is not a probability; the model needs dt < 1/mu (p. 1076)")
    return int(round(n))


def _counting(counting):
    if counting not in COUNTINGS:
        raise ValueError(f"counting must be one of {COUNTINGS}, got {counting!r}")
    return counting


def groups(sigma, delta, mu, dt, T):
    """The three numbers LC depends on."""
    n = slots(sigma, delta, mu, dt, T)
    return {"r": sigma * math.sqrt(dt) / delta, "mu_dt": mu * dt, "n": n}


def hbar(delta, mu, T):
    return -delta * math.expm1(-mu * T)


def lc0(mu, dt, T, counting="section3"):
    """LC as sigma goes to zero: only the slot count and the chance mu*dt are left."""
    n = slots(1.0, 1.0, mu, dt, T)
    m = n - 1 if _counting(counting) == "section3" else n
    q = math.exp(m * math.log1p(-mu * dt))
    return (q - math.exp(-mu * T)) / -math.expm1(-mu * T)


@dataclass
class Solution:
    n: int
    r: float
    mu_dt: float
    hbar: float
    h0: dict          # by counting
    lc: dict          # by counting
    premia: dict      # Theorem 1 u_i by counting; the last decision is a market order and isn't listed
    shading: dict     # (delta - u_i) / (sigma sqrt(dt)), the safety margin in standard deviations


def solve(sigma, delta, mu, dt, T, **search):
    """Both countings from one run of n + 1 slots; h_1 of that run is h_0 of the n slot problem."""
    n = slots(sigma, delta, mu, dt, T)
    sigma, delta, mu, dt, T = float(sigma), float(delta), float(mu), float(dt), float(T)
    h, u = dp(n + 1, dt, delta, mu, sigma, **search)
    hb = hbar(delta, mu, T)
    s = sigma * math.sqrt(dt)
    h0 = {"section3": float(h[1]), "figure6": float(h[0])}
    premia = {"section3": u[1:].copy(), "figure6": u.copy()}
    return Solution(
        n=n, r=s / delta, mu_dt=mu * dt, hbar=hb, h0=h0,
        lc={k: 1.0 - v / hb for k, v in h0.items()},
        premia=premia, shading={k: (delta - v) / s for k, v in premia.items()},
    )


def lc(sigma, delta, mu, dt, T, counting="section3"):
    return solve(sigma, delta, mu, dt, T).lc[_counting(counting)]


def solve_groups(r, mu_dt, n, **search):
    """The same problem with delta = 1 and dt = 1, so only (r, mu*dt, n) are given."""
    return solve(r, 1.0, mu_dt, 1.0, float(n), **search)


def closed_form_lc(r):
    """Corollary 1 as a function of r; NaN where the log isn't positive."""
    r = np.asarray(r, dtype=float)
    if np.any(~np.isfinite(r)) or np.any(r <= 0):
        raise ValueError("r must be positive and finite")
    L = np.log(1.0 / (2.0 * np.pi * r**2))
    out = np.where(L > 0, r * np.sqrt(np.where(L > 0, L, 1.0)), np.nan)
    return out[()] if out.ndim == 0 else out


def closed_form_slope(r):
    """d log LC / d log dt of the closed form, 0.5 - 1/(2 log(1/(2 pi r^2)))."""
    r = np.asarray(r, dtype=float)
    if np.any(~np.isfinite(r)) or np.any(r <= 0):
        raise ValueError("r must be positive and finite")
    L = np.log(1.0 / (2.0 * np.pi * r**2))
    out = np.where(L > 0, 0.5 - 1.0 / (2.0 * np.where(L > 0, L, 1.0)), np.nan)
    return out[()] if out.ndim == 0 else out


def dp_slope(sigma, delta, mu, dts, T, counting="section3"):
    """Least squares slope of log LC on log dt over the given delays."""
    _counting(counting)
    dts = [float(d) for d in dts]
    if len(dts) < 2:
        raise ValueError("need at least two delays for a slope")
    y = np.array([lc(sigma, delta, mu, d, T, counting) for d in dts])
    if np.any(y <= 0):
        raise ValueError("LC is zero or negative at some delay, so log LC isn't defined")
    return float(np.polyfit(np.log(dts), np.log(y), 1)[0])
