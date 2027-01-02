"""The programme with a bid that only jumps (PREDICTIONS_tick.md).

Over one slot the bid moves by h * S, S a Poisson(lam * dt) sum of jumps from a symmetric law on the
integers, given as {k: weight} for k > 0. Buyers come with chance 1 - exp(-mu dt) per slot (rule A).
An order at u over the bid seen dt earlier fills at the bid if u - X <= 0, and with a buyer if
0 < u - X <= delta. LC is against the value without latency, (D.5) of the working paper's Appendix D.

slots picks how a slot is read: "net" (both checks against the move at the slot's end),
"first_passage" (crossed if the bid reaches u at any time in the slot), "one_jump" (at most one jump,
chance 1 - exp(-lam dt)) or "path" (first passage, and buyers at Poisson times inside the slot meet
the order at the bid of that moment). It has no default since 2027-01-01, so every call names it.
"""

import math
from dataclasses import dataclass

import numpy as np
from numba import njit
from scipy.signal import fftconvolve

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

SLOTS = ("net", "first_passage", "one_jump", "path")


def poisson_weights(m):
    """Poisson(m) pmf from 0, cut where the tail falls below 1e-16."""
    if m == 0.0:
        return np.ones(1)
    nmax = int(math.ceil(m + 12.0 * math.sqrt(m) + 40.0))
    n = np.arange(nmax + 1)
    w = np.exp(n * math.log(m) - m - np.array([math.lgamma(k + 1.0) for k in n]))
    tail = np.cumsum(w[::-1])[::-1]
    keep = np.flatnonzero(tail >= 1e-16)
    return w[: keep[-1] + 1] if keep.size else w[:1]


def _mirror(jumps):
    ks, w = _law(jumps)
    J = int(ks[-1])
    law = np.zeros(2 * J + 1)
    law[J + ks] += 0.5 * w
    law[J - ks] += 0.5 * w
    return J, law


def _step(f, law, J):
    """E f(y - xi) for one jump, f zero at y <= 0 (index 0). Exact on y <= len - 1 - J."""
    g = fftconvolve(f, law, mode="full")[J: J + f.size] if f.size > 64 else np.convolve(f, law)[J: J + f.size]
    g[0] = 0.0
    np.clip(g, 0.0, None, out=g)
    return g


def _terms_fp(y0, lam_dt, jumps, w):
    """First passage. For starts y0 (distance below the order, in steps): chance the bid never reaches the
    order, and chance it doesn't and ends e steps below it, e = 1..w."""
    J, law = _mirror(jumps)
    pw = poisson_weights(lam_dt)
    Y = int(max(y0.max(), w)) + (pw.size - 1) * J + 1
    surv = np.ones(Y + 1)
    surv[0] = 0.0
    win = np.zeros((w, Y + 1))
    for e in range(1, w + 1):
        win[e - 1, e] = 1.0
    B = pw[0] * surv
    W = pw[0] * win
    for n in range(1, pw.size):
        surv = _step(surv, law, J)
        win = np.array([_step(x, law, J) for x in win]) if w else win
        B = B + pw[n] * surv
        W = W + pw[n] * win
    yy = np.clip(y0, 0, None)
    out_B = np.where(y0 >= 1, B[yy], 0.0)
    out_W = np.where(y0[None, :] >= 1, W[:, yy], 0.0) if w else np.zeros((0, y0.size))
    return out_B, out_W


def _terms_path(y0, lam, mu, dt, jumps, prem):
    """Path model. Expected premium and chance of no fill over the slot, for starts y0; a buyer fills when
    the order is 1..len(prem) steps above the bid, at premium prem[e - 1]."""
    J, law = _mirror(jumps)
    rate = lam + mu
    pw = poisson_weights(rate * dt)
    a, b = lam / rate, mu / rate
    w = len(prem)
    Y = int(max(y0.max(), w)) + (pw.size - 1) * J + 1
    inwin = np.zeros(Y + 1, bool)
    inwin[1: w + 1] = True
    pay = np.zeros(Y + 1)
    pay[1: w + 1] = prem
    s = np.ones(Y + 1)
    s[0] = 0.0
    g = np.zeros(Y + 1)
    S = pw[0] * s
    R = pw[0] * g
    for n in range(1, pw.size):
        s, g = (a * _step(s, law, J) + b * np.where(inwin, 0.0, s),
                a * _step(g, law, J) + b * np.where(inwin, pay, g))
        s[0] = g[0] = 0.0
        S = S + pw[n] * s
        R = R + pw[n] * g
    yy = np.clip(y0, 0, None)
    return np.where(y0 >= 1, R[yy], 0.0), np.where(y0 >= 1, S[yy], 0.0)


def candidates_slots(h, delta, mu, lam, dt, jumps, slots):
    """Candidate premia and A, B, C (a slot is worth p*A + h1*(B - p*C)) under each slot model."""
    p = -math.expm1(-mu * dt)
    if slots == "net" or lam == 0.0 and slots != "path":
        kmin, pmf = increment(lam * dt, jumps)
        return candidates(kmin, pmf, h, delta)
    if slots == "one_jump":
        J, law = _mirror(jumps)
        stay = math.exp(-lam * dt)
        pmf = (1.0 - stay) * law
        pmf[J] += stay
        return candidates(-J, pmf, h, delta)
    d = _snap(delta / h)
    fd, cd = int(math.floor(d)), int(math.ceil(d))
    kmin, pmf = increment(lam * dt, jumps)
    m = np.arange(kmin, kmin + pmf.size, dtype=np.int64)
    y1, y2 = m, m + cd
    u = np.r_[m * h, m * h + delta]
    if slots == "first_passage":
        e = np.arange(1, cd + 1)
        B1, W1 = _terms_fp(y1, lam * dt, jumps, cd)
        B2, W2 = _terms_fp(y2, lam * dt, jumps, cd)
        C1, A1 = W1[:fd].sum(0), h * (e[:fd, None] * W1[:fd]).sum(0)
        C2, A2 = W2.sum(0), h * ((d - cd + e)[:, None] * W2).sum(0)
        return u, np.r_[A1, A2], np.r_[B1, B2], np.r_[C1, C2]
    if slots == "path":
        R1, S1 = _terms_path(y1, lam, mu, dt, jumps, h * np.arange(1, fd + 1))
        R2, S2 = _terms_path(y2, lam, mu, dt, jumps, h * (d - cd + np.arange(1, cd + 1)))
        z = np.zeros(2 * m.size)
        return u, np.r_[R1, R2] / p, np.r_[S1, S2], z
    raise ValueError(f"slots must be one of {SLOTS}, got {slots!r}")



def _at(u, h, delta):
    """For any premia u: the step the bid has to reach, and how many steps below it a buyer still pays."""
    b = np.array([int(math.ceil(_snap(x / h))) for x in u], dtype=np.int64)
    w = np.array([int(math.floor(_snap((delta - x) / h + bb))) for x, bb in zip(u, b)], dtype=np.int64)
    return b, np.maximum(w, 0)


def slot_terms_at(u, h, delta, mu, lam, dt, jumps=ONE_STEP, *, slots):
    """A, B, C as in candidates_slots, for any finite premia u."""
    u = np.asarray(u, dtype=float)
    p = -math.expm1(-mu * dt)
    if slots in ("net", "one_jump") or lam == 0.0 and slots == "first_passage":
        if slots == "one_jump" and lam > 0:
            J, pmf = _mirror(jumps)
            stay = math.exp(-lam * dt)
            pmf = (1.0 - stay) * pmf
            pmf[J] += stay
            kmin = -J
        else:
            kmin, pmf = increment(lam * dt, jumps)
        x = (kmin + np.arange(pmf.size)) * h
        y = u[:, None] - x[None, :]
        tol = 1e-9 * h
        buy = (y > tol) & (y <= delta + tol)
        return ((pmf * np.where(buy, y, 0.0)).sum(1), (pmf * (y > tol)).sum(1), (pmf * buy).sum(1))
    b, w = _at(u, h, delta)
    if slots == "first_passage":
        W_ = int(w.max()) if w.size else 0
        B, W = _terms_fp(b, lam * dt, jumps, max(W_, 1))
        e = np.arange(1, W.shape[0] + 1)[:, None]
        mask = e <= w[None, :]
        prem = u[None, :] - (b[None, :] - e) * h
        return (np.where(mask, prem * W, 0.0).sum(0), B, np.where(mask, W, 0.0).sum(0))
    if slots == "path":
        A, B = np.zeros(u.size), np.zeros(u.size)
        for i, (x, bb, ww) in enumerate(zip(u, b, w)):
            R, S = _terms_path(np.array([bb]), lam, mu, dt, jumps, x - (bb - np.arange(1, ww + 1)) * h)
            A[i], B[i] = R[0] / p, S[0]
        return A, B, np.zeros(u.size)
    raise ValueError(f"slots must be one of {SLOTS}, got {slots!r}")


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


def solve(h, delta, mu, lam, dt, T, jumps=ONE_STEP, *, slots):
    """Both countings from one run of n + 1 slots, as core.solve."""
    n = _check(h, delta, mu, lam, dt, T)
    if slots not in SLOTS:
        raise ValueError(f"slots must be one of {SLOTS}, got {slots!r}")
    h, delta, mu, lam, dt, T = map(float, (h, delta, mu, lam, dt, T))
    u, A, B, C = candidates_slots(h, delta, mu, lam, dt, jumps, slots)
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


def lc(h, delta, mu, lam, dt, T, counting="section3", jumps=ONE_STEP, *, slots):
    return solve(h, delta, mu, lam, dt, T, jumps, slots=slots).lc[core._counting(counting)]


def policy_value(u, h, delta, mu, lam, dt, jumps=ONE_STEP, *, slots):
    """h_0 of the premia u_0..u_{m-1} followed by a market order, under jump dynamics."""
    if slots != "net":
        return _policy_value_slots(u, h, delta, mu, lam, dt, jumps, slots)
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


def _policy_value_slots(u, h, delta, mu, lam, dt, jumps, slots):
    u = np.asarray(u, dtype=float)
    p = -math.expm1(-float(mu) * float(dt))
    fin = np.unique(u[np.isfinite(u)])
    terms = dict(zip(fin, zip(*slot_terms_at(fin, h, delta, mu, lam, dt, jumps, slots=slots)))) if fin.size else {}
    v = 0.0
    for ui in u[::-1]:
        if ui == math.inf:
            continue
        if ui == -math.inf:
            v = 0.0
            continue
        A, B, C = terms[ui]
        v = p * A + v * (B - p * C)
    return v


def brownian_policy_lc(sigma, h, delta, mu, lam, dt, T, counting="section3", jumps=ONE_STEP, *, slots):
    """LC under jump dynamics of the premia that are best for the Brownian bid (rule A)."""
    from . import arrivals
    sol = arrivals.solve(sigma, delta, mu, dt, T, arrivals="poisson")
    u = sol.premia[core._counting(counting)]
    v = policy_value(u, h, delta, mu, lam, dt, jumps, slots=slots)
    q = cross_chance(h, delta, jumps) if lam > 0 else 0.0
    return 1.0 - v / hbar(delta, mu, lam, q, T)
