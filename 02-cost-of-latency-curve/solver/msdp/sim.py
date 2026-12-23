"""Simulating the Section 3 trader, to check the dynamic programme from outside the recursion.

Prices are drawn at slot ends only, which is all the model uses. Two policies share every path and
every buyer: premium u_i + k * (last bid move), so k = 0 is the peg.
"""

import math

import numpy as np
from numba import njit


@njit(cache=True)
def _paths(rng, n_paths, u, dt, delta, mu, sigma, k_a, k_b):
    s = sigma * math.sqrt(dt)
    p = mu * dt
    m = u.shape[0]
    # sums of: payoff a, payoff a minus bid at the sale, the same for b, and the paired difference
    acc = np.zeros(5)
    acc2 = np.zeros(5)
    for _ in range(n_paths):
        S = 0.0
        last = 0.0
        pa = 0.0
        pb = 0.0
        ca = 0.0
        cb = 0.0
        da = False
        db = False
        for i in range(m):
            la = S + u[i] + k_a * last
            lb = S + u[i] + k_b * last
            X = s * rng.standard_normal()
            S += X
            buyer = rng.random() < p
            if not da:
                if S >= la:
                    pa, ca, da = S, 0.0, True
                elif buyer and la <= S + delta:
                    pa, ca, da = la, la - S, True
            if not db:
                if S >= lb:
                    pb, cb, db = S, 0.0, True
                elif buyer and lb <= S + delta:
                    pb, cb, db = lb, lb - S, True
            if da and db:
                break
            last = X
        if not (da and db):
            # the last decision is a market order, sold at the bid one slot later
            S += s * rng.standard_normal()
            if not da:
                pa, ca = S, 0.0
            if not db:
                pb, cb = S, 0.0
        x = (pa, ca, pb, cb, pb - pa)
        for j in range(5):
            acc[j] += x[j]
            acc2[j] += x[j] * x[j]
    return acc, acc2


def simulate_batch(seed, b, n_paths, u, dt, delta, mu, sigma, k_a=0.0, k_b=0.0):
    """Sums and sums of squares for one batch; seed is a list of ints, the batch number is added to it."""
    rng = np.random.default_rng(np.random.SeedSequence(list(seed) + [b]))
    a1, a2 = _paths(rng, n_paths, np.ascontiguousarray(u, dtype=float), float(dt), float(delta), float(mu),
                    float(sigma), float(k_a), float(k_b))
    return a1, a2


def summarize(acc, acc2, n_paths, hbar):
    """LC of policy a two ways, the same for b, and b minus a in LC units, each with its standard error."""
    mean = np.asarray(acc) / n_paths
    se = np.sqrt(np.maximum(np.asarray(acc2) / n_paths - mean**2, 0.0) / n_paths)
    lc = 1.0 - mean / hbar
    out = {"paths": int(n_paths),
           "a_plain": (lc[0], se[0] / hbar), "a_cv": (lc[1], se[1] / hbar),
           "b_plain": (lc[2], se[2] / hbar), "b_cv": (lc[3], se[3] / hbar),
           # value of b over a, as a share of hbar; positive means b did better
           "b_minus_a": (mean[4] / hbar, se[4] / hbar)}
    return {k: (float(v[0]), float(v[1])) if isinstance(v, tuple) else v for k, v in out.items()}


def simulate(seed, n_paths, u, dt, delta, mu, sigma, hbar, k_a=0.0, k_b=0.0, batch=100_000):
    seed = [seed] if np.isscalar(seed) else list(seed)
    acc, acc2 = np.zeros(5), np.zeros(5)
    done, b = 0, 0
    while done < n_paths:
        k = min(batch, n_paths - done)
        a1, a2 = simulate_batch(seed, b, k, u, dt, delta, mu, sigma, k_a, k_b)
        acc += a1
        acc2 += a2
        done += k
        b += 1
    return summarize(acc, acc2, n_paths, hbar)
