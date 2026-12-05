"""One batch of paths, every arm on the same bid path and the same buyers.

Arms, as in PREDICTIONS.md and DEVIATIONS.md
  C    peg at bid + delta, fills at the first buyer
  D0e  reprice every dt at bid + delta, a buyer fills against the bid at the start of its slot,
       a slot has a buyer if the Poisson process puts one there (chance 1 - exp(-mu dt))
  D0b  the same with chance mu dt per slot
  L    the latency model of Section 3, pegs u_i from the dynamic program, chance mu dt per slot
  D1   reprice every dt at bid + delta - c s, a buyer fills against the bid when it arrives,
       and the order fills at its limit if the bid touches it; one column per c on the grid

The chance mu dt is built from the Poisson buyers plus extra slots drawn with chance q, so that
D0b and L share every Poisson buyer with the other arms.
"""

import math

import numpy as np
from numba import njit

C, D0E, D0B, L = 0, 1, 2, 3
N_FIXED = 4


@njit(cache=True)
def run_batch(rng, n_paths, n, dt, delta, mu, sigma, u, cs):
    T = n * dt
    s = sigma * math.sqrt(dt)
    q = (mu * dt + math.expm1(-mu * dt)) / math.exp(-mu * dt)
    nc = cs.shape[0]
    na = N_FIXED + nc
    total = np.zeros(na)
    total2 = np.zeros(na)
    gap = np.zeros(na)      # C minus the arm, path by path
    gap2 = np.zeros(na)
    gapL = np.zeros(na)     # gap times L's gap, for ratios to L
    pay = np.zeros(na)
    done = np.zeros(na, dtype=np.bool_)
    shade = delta - cs * s
    # largest shading that is still a resting order; deeper ones sell at the bid at once
    lowest = delta
    for k in range(nc):
        if shade[k] > 0.0 and shade[k] < lowest:
            lowest = shade[k]
    var_unit = sigma * sigma

    for _ in range(n_paths):
        k_buyers = rng.poisson(mu * T)
        times = np.sort(rng.random(k_buyers) * T)
        nxt_extra = rng.geometric(q) - 1 if q > 0.0 else n + 1
        for a in range(na):
            done[a] = False
            pay[a] = 0.0
        left = na
        S = 0.0
        S_prev = 0.0
        ib = 0
        for j in range(n):
            # start of slot j, bid S = S(T_j)
            in_slot = ib < k_buyers and times[ib] < (j + 1) * dt
            bern = in_slot or nxt_extra == j
            if nxt_extra == j:
                nxt_extra = j + rng.geometric(q)
            if j >= 1 and not done[L]:
                ell = S_prev + u[j - 1]
                if S >= ell:
                    pay[L] = S
                    done[L] = True
                    left -= 1
                elif bern and ell <= S + delta:
                    pay[L] = ell
                    done[L] = True
                    left -= 1
            if bern and not done[D0B]:
                pay[D0B] = S + delta
                done[D0B] = True
                left -= 1
            if in_slot and not done[D0E]:
                pay[D0E] = S + delta
                done[D0E] = True
                left -= 1
            S0 = S
            if j == 0:
                # a limit at or below the bid is a market order, sold at once
                for k in range(nc):
                    a = N_FIXED + k
                    if shade[k] <= 0.0:
                        pay[a] = S
                        done[a] = True
                        left -= 1
            # walk the slot through each buyer in it
            t = j * dt
            x = S
            while True:
                last = not (ib < k_buyers and times[ib] < (j + 1) * dt)
                t1 = (j + 1) * dt if last else times[ib]
                h = t1 - t
                y = x + math.sqrt(var_unit * h) * rng.standard_normal()
                # does the bid touch a D1 limit inside (t, t1)? skipped when even the
                # lowest limit has a chance below exp(-70) of being touched
                lim = S0 + lowest
                if h > 0.0 and (x >= lim or y >= lim or 2.0 * (lim - x) * (lim - y) < 70.0 * var_unit * h):
                    v = 1.0 - rng.random()
                    top = 0.5 * ((x + y) + math.sqrt((x - y) ** 2 - 2.0 * var_unit * h * math.log(v)))
                    for k in range(nc):
                        a = N_FIXED + k
                        if not done[a] and top >= S0 + shade[k]:
                            pay[a] = S0 + shade[k]
                            done[a] = True
                            left -= 1
                x = y
                t = t1
                if last:
                    break
                # a buyer at t
                ib += 1
                if not done[C]:
                    pay[C] = x + delta
                    done[C] = True
                    left -= 1
                for k in range(nc):
                    a = N_FIXED + k
                    if not done[a] and S0 + shade[k] <= x + delta:
                        pay[a] = S0 + shade[k]
                        done[a] = True
                        left -= 1
            S_prev = S
            S = x
            if left == 0:
                break
        # anything still open sells at the bid at T
        if left > 0:
            for a in range(na):
                if not done[a]:
                    pay[a] = S
        for a in range(na):
            total[a] += pay[a]
            total2[a] += pay[a] * pay[a]
            d = pay[C] - pay[a]
            gap[a] += d
            gap2[a] += d * d
            gapL[a] += d * (pay[C] - pay[L])
    return total, total2, gap, gap2, gapL
