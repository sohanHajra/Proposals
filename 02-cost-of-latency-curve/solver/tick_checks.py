"""Checks K1 to K9 in PREDICTIONS_tick.md, run once, into results/tick_checks.json."""

import json
import math
import subprocess
import sys

import numpy as np

from msdp import arrivals, core, tick
from run_checks import GS, HERE, RESULTS, commit, plain

SEED = 20261227
BASE = "4818ebb"
T = 10.0
MS = (1, 10, 50, 100, 250, 500)
C = core.COUNTINGS
D = 0.01
K3_SET = [(0.5, 0.8, 0.12), (0.5, 30.0, 3.8), (3.5, 0.8, 3.8), (3.5, 30.0, 0.12)]
K4_GRID = [(lam, hd, mu) for lam in (0.5, 3.5, 20.0) for hd in (0.1, 1.0, 30.0) for mu in (0.1, 4.0)]
K5_X = (0.5, math.log(2), 0.9, 0.99, 1.0, 1.01, 1.5, 1.88)


def k1():
    worst = 0.0
    for ms in MS:
        dt = ms / 1000
        sol = tick.solve(0.01, GS["delta"], GS["mu"], 0.0, dt, T, slots="net")
        for c in C:
            worst = max(worst, abs(sol.lc[c] - arrivals.lc0(GS["mu"] * dt, sol.n, c, "poisson")))
    return {"worst": worst, "pass": worst <= 1e-12}


def k2():
    s, d, mu = GS["sigma"], GS["delta"], GS["mu"]
    out, ok = {}, True
    for dt in (0.1, 0.5):
        b = arrivals.solve(s, d, mu, dt, T, arrivals="poisson").lc
        for c in C:
            gaps = []
            for ld in (10, 100, 1000, 10000):
                lam = ld / dt
                gaps.append(abs(tick.solve(s / math.sqrt(lam), d, mu, lam, dt, T, slots="net").lc[c] - b[c]))
            out[f"{dt:g}_{c}"] = gaps
            ok &= bool(np.all(np.diff(gaps) < 0) and gaps[-1] < 0.002)
    return {"gaps": out, "pass": ok}


def k3():
    rows, ok, ok_q0 = [], True, True
    for lam, hd, mu in K3_SET:
        sols = [tick.solve(hd * D, D, mu, lam, ms / 1000, T, slots="net") for ms in (1, 0.1, 0.01)]
        lc = [x.lc["section3"] for x in sols]
        good = bool(lc[0] > lc[1] > lc[2] and lc[2] < 1e-3)
        slope = float(np.polyfit(np.log([1, 0.1, 0.01]), np.log(lc), 1)[0]) if min(lc) > 0 else None
        rows.append({"lam": lam, "h_over_delta": hd, "mu": mu, "q": sols[0].q, "lc": lc,
                     "lc_plain": [x.lc_plain["section3"] for x in sols], "slope": slope, "pass": good})
        ok &= good
        if sols[0].q == 0:
            ok_q0 &= good
    return {"rows": rows, "pass": ok}, ok_q0, [v for r in rows for v in r["lc_plain"]]


def k4():
    rows, ok, ok_q0, plain_all = [], True, True, []
    for lam, hd, mu in K4_GRID:
        sols = [tick.solve(hd * D, D, mu, lam, ms / 1000, T, slots="net") for ms in MS]
        lc = [x.lc["section3"] for x in sols]
        good = bool(np.all(np.diff(lc) >= -1e-9))
        plain_all += [x.lc_plain[c] for x in sols for c in C]
        rows.append({"lam": lam, "h_over_delta": hd, "mu": mu, "q": sols[0].q, "lc": lc,
                     "lc_plain": [x.lc_plain["section3"] for x in sols], "pass": good})
        ok &= good
        if sols[0].q == 0:
            ok_q0 &= good
    return {"rows": rows, "failing": [r for r in rows if not r["pass"]], "pass": ok}, ok_q0, plain_all


def k5_at(hd):
    dt, lam = 0.5, 3.5
    sols = [tick.solve(hd * D, D, x / dt, lam, dt, T, slots="net") for x in K5_X]
    lc = {c: [s.lc[c] for s in sols] for c in C}
    inside = all(np.isfinite(v) and 0.0 <= v <= 1.0 for c in C for v in lc[c])
    i0 = K5_X.index(0.99)
    steps = max(abs(lc[c][i + 1] - lc[c][i]) for c in C for i in (i0, i0 + 1))
    return {"mu_dt": list(K5_X), "q": sols[0].q, "lc": lc, "lc_plain": {c: [s.lc_plain[c] for s in sols] for c in C},
            "largest_step_0.99_to_1.01": steps, "pass": bool(inside and steps < 0.01)}


def k6():
    g = np.random.default_rng(np.random.SeedSequence([SEED, 6]))
    worst_short, worst_beat = 0.0, 0.0
    for _ in range(300):
        h = math.exp(g.uniform(math.log(0.05), math.log(20)))
        lam_dt = math.exp(g.uniform(math.log(1e-3), math.log(30)))
        jumps = tick.ONE_STEP if g.random() < 0.5 else {k: g.random() for k in range(1, int(g.integers(2, 8)))}
        p = g.uniform(0.001, 0.9)
        h1 = g.uniform(0, 1)
        kmin, pmf = tick.increment(lam_dt, jumps)
        u, A, B, Cc = tick.candidates(kmin, pmf, h, 1.0)
        best = max(h1, 0.0, float(np.max(p * A + h1 * (B - p * Cc))))
        x = (kmin + np.arange(pmf.size)) * h
        grid = np.linspace(x[0] - 2.0, x[-1] + 3.0, 20001)

        def val(uu):
            out = []
            for i in range(0, uu.size, 500):
                y = uu[i:i + 500, None] - x[None, :]
                buy = (y > 0) & (y <= 1.0)
                out.append(p * (pmf * np.where(buy, y, 0)).sum(1)
                           + h1 * ((pmf * (y > 0)).sum(1) - p * (pmf * buy).sum(1)))
            return np.concatenate(out)

        gbest = max(h1, 0.0, float(val(grid).max()))
        both = max(gbest, float(val(u).max()))
        worst_short = max(worst_short, gbest - best)
        worst_beat = max(worst_beat, both - best)
    return {"grid_above_candidates": worst_short, "grid_plus_candidates_above": worst_beat,
            "pass": worst_short <= 1e-12 and worst_beat <= 1e-12}


def simulate(h, delta, mu, lam, dt, jumps, paths, seed):
    sol = tick.solve(h, delta, mu, lam, dt, T, jumps, slots="net")
    prem = sol.premia["figure6"]
    kmin, pmf = tick.increment(lam * dt, jumps)
    g = np.random.default_rng(np.random.SeedSequence([SEED, seed]))
    bid = np.zeros(paths)
    sale = np.full(paths, np.nan)
    live = np.ones(paths, bool)
    p = sol.p
    for u in prem:
        idx = np.flatnonzero(live)
        if u == -math.inf:
            sale[idx] = bid[idx]
            live[idx] = False
            break
        X = (kmin + g.choice(pmf.size, idx.size, p=pmf)) * h
        buyer = g.random(idx.size) < p
        if u != math.inf:
            y = u - X
            cross = y <= 0
            fill = (~cross) & buyer & (y <= delta)
            sale[idx[cross]] = bid[idx[cross]] + X[cross]
            sale[idx[fill]] = bid[idx[fill]] + u
            live[idx[cross | fill]] = False
        bid[idx] += X
    sale[live] = bid[live]
    se = float(sale.std(ddof=1) / math.sqrt(paths))
    z = (float(sale.mean()) - sol.h0["figure6"]) / se
    return {"h0": sol.h0["figure6"], "mean": float(sale.mean()), "se": se, "z": z}


def k7():
    pts = [dict(h=1.0 * D, delta=D, mu=0.12, lam=3.5, dt=0.5, jumps=tick.ONE_STEP),
           dict(h=0.5 * D, delta=D, mu=3.8, lam=3.5, dt=0.1, jumps={k: 1.0 / k for k in range(1, 7)}),
           dict(h=1.0 * D, delta=D, mu=1.88 / 0.5, lam=3.5, dt=0.5, jumps=tick.ONE_STEP)]
    rows = [simulate(**pt, paths=400_000, seed=70 + i) for i, pt in enumerate(pts)]
    return {"rows": rows, "pass": all(abs(r["z"]) <= 3 for r in rows)}


def k8():
    top = HERE.parent.parent
    same = {}
    for f in ("msdp/core.py", "msdp/arrivals.py", "msdp/model.py"):
        old = subprocess.run(["git", "-C", str(top), "show", f"{BASE}:02-cost-of-latency-curve/solver/{f}"],
                             capture_output=True).stdout
        same[f] = old == (HERE / f).read_bytes()
    t = subprocess.run([sys.executable, "-m", "pytest", "-q", "tests", "--ignore=tests/test_tick.py"], cwd=HERE,
                       capture_output=True, text=True)
    return {"unchanged": same, "old_tests": t.stdout.strip().splitlines()[-1],
            "pass": all(same.values()) and t.returncode == 0}


def main():
    c0 = commit()
    if c0.endswith("+changes"):
        sys.exit(f"uncommitted solver code: {c0}")
    checks = {"K1": k1(), "K2": k2()}
    checks["K3"], k3_q0, k3_plain = k3()
    checks["K4"], k4_q0, k4_plain = k4()
    checks["K5"] = k5_at(1.0)
    k5_q0 = k5_at(0.8)
    checks["K6"] = k6()
    checks["K7"] = k7()
    checks["K8"] = k8()
    plain_all = k3_plain + k4_plain + [v for c in C for v in checks["K5"]["lc_plain"][c]] + \
        [v for c in C for v in k5_q0["lc_plain"][c]]
    checks["K9"] = {"lc_plain_min": min(plain_all), "lc_plain_max": max(plain_all),
                    "K3_where_q_is_0": k3_q0, "K4_where_q_is_0": k4_q0, "K5_at_h_over_delta_0.8": k5_q0,
                    "pass": bool(0.0 <= min(plain_all) and max(plain_all) <= 1.0 and k3_q0 and k4_q0
                                 and k5_q0["pass"])}
    names = sorted(checks)
    out = {"checks": checks, "passed": [k for k in names if checks[k]["pass"]],
           "failed": [k for k in names if not checks[k]["pass"]],
           "provenance": {"code_commit": c0, "inputs": []}}
    (RESULTS / "tick_checks.json").write_text(json.dumps(out, indent=1, default=plain, ensure_ascii=False) + "\n")
    print(json.dumps({"passed": out["passed"], "failed": out["failed"]}))


if __name__ == "__main__":
    main()
