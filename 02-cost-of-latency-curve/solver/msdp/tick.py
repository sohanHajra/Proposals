"""The programme with a bid that only jumps (PREDICTIONS_tick.md).

Over one slot the bid moves by h * S, S a Poisson(lam * dt) sum of jumps from a symmetric law on the
integers, given as {k: weight} for k > 0. Buyers come with chance 1 - exp(-mu dt) per slot (rule A).
An order at u over the bid seen dt earlier fills at the bid if u - X <= 0, and with a buyer if
0 < u - X <= delta. LC is against the value without latency, (D.5) of the working paper's Appendix D.
"""

import math
from dataclasses import dataclass

import numpy as np
from numba import njit

from . import core

ONE_STEP = {1: 1.0}
CUT = 1e-15


def _law(jumps):
    if not jumps:
        raise ValueError("jumps must name at least one size")
    ks = np.array(sorted(int(k) for k in jumps), dtype=np.int64)
    if ks[0] <= 0:
        raise ValueError("jump sizes are given for k > 0 only; the law is mirrored")
    w = np.array([float(jumps[k]) for k in ks])
    if np.any(~np.isfinite(w)) or np.any(w < 0) or w.sum() <= 0:
        raise ValueError("jump weights must be non negative and not all zero")
    return ks, w / w.sum()


def increment(lam_dt, jumps=ONE_STEP):
    """Law of S over one slot as (kmin, pmf on kmin, kmin + 1, ...)."""
    if not (lam_dt >= 0.0 and math.isfinite(lam_dt)):
        raise ValueError(f"lam*dt must be finite and non negative, got {lam_dt}")
    if lam_dt == 0.0:
        return 0, np.ones(1)
    ks, w = _law(jumps)
    nmax = int(math.ceil(lam_dt + 12.0 * math.sqrt(lam_dt) + 40.0))
    span = int(ks[-1]) * nmax
    L = 1 << int(math.ceil(math.log2(2 * span + 1)))
    one = np.zeros(L)
    one[ks] += 0.5 * w
    one[-ks] += 0.5 * w
    phi = np.fft.rfft(one)
    pmf = np.fft.irfft(np.exp(lam_dt * (phi - 1.0)), L)
    pmf = np.roll(pmf, span)[: 2 * span + 1]
    pmf[pmf < CUT] = 0.0
    nz = np.flatnonzero(pmf)
    pmf = pmf[nz[0]: nz[-1] + 1]
    return int(nz[0]) - span, pmf / pmf.sum()


def cross_chance(h, delta, jumps=ONE_STEP):
    """q, the chance that one jump is delta or more upward."""
    ks, w = _law(jumps)
    big = ks * h >= delta * (1.0 - 1e-12)
    return 0.5 * float(w[big].sum())


def hbar(delta, mu, lam, q, T):
    a = mu + lam * q
    return delta * mu / a * -math.expm1(-a * T)


def _snap(x):
    return float(round(x)) if abs(x - round(x)) < 1e-9 * max(1.0, abs(x)) else x


def candidates(kmin, pmf, h, delta):
    """Premia u and, for each, A, B, C so that a slot is worth p*A + h1*(B - p*C)."""
    d = _snap(delta / h)
    fd, cd = int(math.floor(d)), int(math.ceil(d))
    k = kmin + np.arange(pmf.size)
    cP = np.r_[0.0, np.cumsum(pmf)]
    cK = np.r_[0.0, np.cumsum(k * pmf)]

    def S(c, a, b):  # sum over k in [a, b] of the support
        i = np.clip(a - kmin, 0, pmf.size)
        j = np.clip(b - kmin + 1, 0, pmf.size)
        j = np.maximum(i, j)
        return c[j] - c[i]

    m = k[pmf > 0]
    # u = m h: k >= m fill at the bid, k in [m - fd, m - 1] meet a buyer
    C1 = S(cP, m - fd, m - 1)
    A1 = h * (m * C1 - S(cK, m - fd, m - 1))
    B1 = S(cP, np.full_like(m, kmin), m - 1)
    # u = m h + delta: k >= m + cd fill, k in [m, m + cd - 1] meet a buyer
    C2 = S(cP, m, m + cd - 1)
    A2 = h * ((m + d) * C2 - S(cK, m, m + cd - 1))
    B2 = S(cP, np.full_like(m, kmin), m + cd - 1)
    u = np.r_[m * h, m * h + delta]
    return u, np.r_[A1, A2], np.r_[B1, B2], np.r_[C1, C2]


@njit(cache=True)
def _dp(N, A, B, C, p):
    h = np.zeros(N)
    j = np.zeros(max(N - 1, 0), np.int64)
    for i in range(N - 2, -1, -1):
        h1 = h[i + 1]
        best, bj = h1, -1          # never fill
        if 0.0 > best:
            best, bj = 0.0, -2     # market order
        for c in range(A.shape[0]):
            v = p * A[c] + h1 * (B[c] - p * C[c])
            if v > best:
                best, bj = v, c
        h[i] = best
        j[i] = bj
    return h, j


@dataclass
class Solution:
    n: int
    lam_dt: float
    p: float
    q: float
    hbar: float
    h0: dict
    lc: dict
    lc_plain: dict    # against delta (1 - exp(-mu T)), the value without latency in the slot model
    premia: dict


def _check(sigma_like, delta, mu, lam, dt, T):
    for k, v in (("delta", delta), ("mu", mu), ("dt", dt), ("T", T), ("h", sigma_like)):
        v = core._number(k, v)
        if v <= 0.0:
            raise ValueError(f"{k} must be positive, got {v}")
    lam = core._number("lam", lam)
    if lam < 0.0:
        raise ValueError(f"lam must be non negative, got {lam}")
    return core.slots(1.0, 1.0, 1e-300, dt, T)


def solve(h, delta, mu, lam, dt, T, jumps=ONE_STEP):
    """Both countings from one run of n + 1 slots, as core.solve."""
    n = _check(h, delta, mu, lam, dt, T)
    h, delta, mu, lam, dt, T = map(float, (h, delta, mu, lam, dt, T))
    kmin, pmf = increment(lam * dt, jumps)
    u, A, B, C = candidates(kmin, pmf, h, delta)
    p = -math.expm1(-mu * dt)
    hv, j = _dp(n + 1, A, B, C, p)
    q = cross_chance(h, delta, jumps) if lam > 0 else 0.0
    hb = hbar(delta, mu, lam, q, T)
    prem = np.where(j >= 0, u[np.maximum(j, 0)], np.where(j == -1, np.inf, -np.inf))
    h0 = {"section3": float(hv[1]), "figure6": float(hv[0])}
    return Solution(n=n, lam_dt=lam * dt, p=p, q=q, hbar=hb, h0=h0,
                    lc={k: 1.0 - v / hb for k, v in h0.items()},
                    lc_plain={k: 1.0 - v / core.hbar(delta, mu, T) for k, v in h0.items()},
                    premia={"section3": prem[1:].copy(), "figure6": prem.copy()})


def lc(h, delta, mu, lam, dt, T, counting="section3", jumps=ONE_STEP):
    return solve(h, delta, mu, lam, dt, T, jumps).lc[core._counting(counting)]


def policy_value(u, h, delta, mu, lam, dt, jumps=ONE_STEP):
    """h_0 of the premia u_0..u_{m-1} followed by a market order, under jump dynamics."""
    kmin, pmf = increment(float(lam) * float(dt), jumps)
    x = (kmin + np.arange(pmf.size)) * float(h)
    p = -math.expm1(-float(mu) * float(dt))
    v = 0.0
    for ui in np.asarray(u, dtype=float)[::-1]:
        if ui == math.inf:
            continue
        if ui == -math.inf:
            v = 0.0
            continue
        y = ui - x
        buy = (y > 0) & (y <= delta)
        v = p * float(np.sum(pmf[buy] * y[buy])) + v * (float(np.sum(pmf[y > 0])) - p * float(np.sum(pmf[buy])))
    return v


def brownian_policy_lc(sigma, h, delta, mu, lam, dt, T, counting="section3", jumps=ONE_STEP):
    """LC under jump dynamics of the premia that are best for the Brownian bid (rule A)."""
    from . import arrivals
    sol = arrivals.solve(sigma, delta, mu, dt, T, arrivals="poisson")
    u = sol.premia[core._counting(counting)]
    v = policy_value(u, h, delta, mu, lam, dt, jumps)
    q = cross_chance(h, delta, jumps) if lam > 0 else 0.0
    return 1.0 - v / hbar(delta, mu, lam, q, T)
