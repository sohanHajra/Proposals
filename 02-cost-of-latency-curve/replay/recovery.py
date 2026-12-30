"""The recovery test in RECOVERY_TEST.md: the compiled engine on books simulated from the model, against the
dynamic programme's LC.

    python recovery.py --out results/recovery --cell POINT DELAY_MS     one point and delay, written once
    python recovery.py --out results/recovery --summary                  the pass rule over every cell
    python recovery.py --time EPISODES DELAY_MS                          speed only, on other seeds

Per episode values go to --values (outside git); each cell's file keeps the measured and model LCs.
"""

import argparse
import json
import math
import resource
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "solver"))
import engine as E  # noqa: E402
import fast_engine as F  # noqa: E402
import model_books as MB  # noqa: E402
from msdp import arrivals  # noqa: E402

SEED, BOOT_SEED, BOOT_DRAWS = 20261228, 20261128, 500
EPISODES, T, SPACING_US = 20_000, 10.0, 20_000_000
DELAYS_MS = (1, 10, 50, 100, 250, 500)
DELTA = 0.058
MU_GS = 12.03 / 60
START, LO, SIZE = 1_000_000, 800_000, 400_000
T0 = 1_000_000_000
# name, sigma per sqrt s, mu per s, under the pass rule
POINTS = [("goldman", 1.92 / math.sqrt(23_400), MU_GS, True),
          ("r0.03", 0.03 * DELTA / math.sqrt(0.1), MU_GS, True),
          ("r0.15", 0.15 * DELTA / math.sqrt(0.1), MU_GS, True),
          ("r0.35", 0.35 * DELTA / math.sqrt(0.1), MU_GS, True),
          ("btc_like", 0.15 * DELTA / math.sqrt(0.1), 3.77, False)]


def settings(d):
    st = [E.Setting("cross")] + [E.Setting("zero", queue=q) for q in E.RULES]
    st += [E.Setting("delay", d, q, a, c) for q in E.RULES for a in E.ARRIVALS for c in ("section3", "figure6")]
    return st


def simulate(point, d, n_eps, seed):
    _, sigma, mu, _ = POINTS[point]
    tick = DELTA / 1000
    sol = arrivals.solve(sigma, DELTA, mu, d / 1000, T, arrivals="poisson")
    st = settings(d)
    dt = d * 1000
    n = sol.n
    eps = [T0 + e * SPACING_US for e in range(n_eps)]
    run = F.FastRun(st, {(d, c): u for c, u in sol.premia.items()}, tick, DELTA, eps, LO, SIZE)
    per = max(1, 4_000_000 // (4 * (n + 1) + 16))
    for a in range(0, n_eps, per):
        cols = []
        for e in range(a, min(a + per, n_eps)):
            rng = np.random.default_rng(np.random.SeedSequence([seed, point, d, e]))
            cols.append(MB.episode_arrays(rng, eps[e], dt, n + 1, sigma, DELTA, mu, tick, START,
                                          eps[e] + T * 1e6 + dt))
        ev = MB.sort_events({k: np.concatenate([c[k] for c in cols]) for k in cols[0]})
        run.feed(ev, final=a + per >= n_eps)
    return run, sol


def lc_of(v0, vd, vc):
    return 1.0 - np.mean(vd - vc) / np.mean(v0 - vc)


def measure(res, sol, mu):
    v = {k: np.asarray(x, float) for k, x in res["values"].items()}
    n = len(v["cross"])
    rng = np.random.default_rng(BOOT_SEED)
    idx = rng.integers(0, n, (BOOT_DRAWS, n))
    out = {}
    for k in v:
        if k in ("cross",) or k.startswith("zero"):
            continue
        _, q, arr, c = k.split("/")
        a, b, cc = v[f"zero/{q}"], v[k], v["cross"]
        ok = ~(np.isnan(a) | np.isnan(b) | np.isnan(cc))
        m = lc_of(a[ok], b[ok], cc[ok])
        boot = np.empty(BOOT_DRAWS)
        for i in range(BOOT_DRAWS):
            j = idx[i][ok[idx[i]]]
            boot[i] = lc_of(a[j], b[j], cc[j])
        se = float(np.std(boot, ddof=1))
        model = float(sol.lc[c])
        out[k] = {"measured": float(m), "model": model, "se": se, "z": (float(m) - model) / se,
                  "episodes_used": int(ok.sum())}
    hb = DELTA * -math.expm1(-mu * T)
    v0 = {}
    for q in E.RULES:
        a = v[f"zero/{q}"]
        a = a[~np.isnan(a)]
        se = float(np.std(a, ddof=1) / math.sqrt(len(a)))
        v0[q] = {"mean": float(a.mean()), "model": hb, "se": se, "z": (float(a.mean()) - hb) / se}
    return out, v0


def stamp():
    top = HERE.parent.parent
    c = subprocess.run(["git", "-C", str(top), "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
    d = subprocess.run(["git", "-C", str(top), "status", "--porcelain", "--", str(HERE)], capture_output=True,
                       text=True)
    return c.stdout.strip() + ("+changes" if d.stdout.strip() else "")


def cell(out, values, point, d):
    f = out / f"{POINTS[point][0]}_{d}ms.json"
    if f.exists():
        sys.exit(f"{f} exists; not running")
    t, c = time.perf_counter(), resource.getrusage(resource.RUSAGE_SELF)
    run, sol = simulate(point, d, EPISODES, SEED)
    res = run.result()
    r = resource.getrusage(resource.RUSAGE_SELF)
    lcs, v0 = measure(res, sol, POINTS[point][2])
    vf = Path(values) / f"{POINTS[point][0]}_{d}ms.npz"
    vf.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(vf, keys=np.array(run.keys), values=run.vals)
    body = {"point": POINTS[point][0], "sigma": POINTS[point][1], "delta": DELTA, "mu": POINTS[point][2],
            "tick": DELTA / 1000, "delay_ms": d, "T": T, "n": sol.n, "r": sol.r, "mu_dt": sol.mu_dt,
            "under_pass_rule": POINTS[point][3], "episodes": res["episodes"], "skipped": res["skipped"],
            "short_book": res["short_book"], "no_bid_at_decision": res["no_bid_at_decision"],
            "dropped": res["dropped"], "lc": lcs, "v0": v0,
            "cpu_s": (r.ru_utime + r.ru_stime) - (c.ru_utime + c.ru_stime), "wall_s": time.perf_counter() - t,
            "peak_rss_mb": r.ru_maxrss / 1024,
            "provenance": {"code_commit": stamp(), "episode_seeds": f"SeedSequence([{SEED}, point, delay_ms, episode])",
                           "bootstrap": f"{BOOT_DRAWS} draws over episodes, default_rng({BOOT_SEED})",
                           "random_queue_seed": "engine default (20261128, setting index)",
                           "values_file": vf.name}}
    out.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(body, indent=1))
    p = body["lc"][f"{d}ms/front/walk/section3"]
    print(json.dumps({"cell": f.name, "z": p["z"], "wall_s": body["wall_s"]}))


def summary(out):
    f = out / "summary.json"
    if f.exists():
        sys.exit(f"{f} exists; not writing over it")
    cells = {}
    for i, (name, _, _, _) in enumerate(POINTS):
        for d in DELAYS_MS:
            cells[(i, d)] = json.loads((out / f"{name}_{d}ms.json").read_text())
    key = "{}ms/front/walk/section3"
    rule = [(i, d) for (i, d) in cells if POINTS[i][3]]
    z = np.array([cells[c]["lc"][key.format(c[1])]["z"] for c in rule])
    chi2 = float(np.sum(z ** 2))
    p = float(stats.chi2.sf(chi2, len(z)))
    res = {"cells": len(z), "max_abs_z": float(np.max(np.abs(z))), "all_within_3": bool(np.all(np.abs(z) <= 3)),
           "chi2": chi2, "df": len(z), "p": p, "count_abs_z_above_2": int(np.sum(np.abs(z) > 2)),
           "pass": bool(np.all(np.abs(z) <= 3) and p >= 0.01),
           "table": {f"{POINTS[i][0]} {d}ms": {k: cells[(i, d)]["lc"][key.format(d)][k]
                                              for k in ("measured", "model", "se", "z")} for (i, d) in cells},
           "beside": {}}
    for (i, d), c in cells.items():
        b = {"v0_front_z": c["v0"]["front"]["z"]}
        for k, x in c["lc"].items():
            if k != key.format(d):
                b[k.split("ms/", 1)[1]] = x["z"]
        res["beside"][f"{POINTS[i][0]} {d}ms"] = b
    res["provenance"] = {"code_commit": stamp(), "cells_from": sorted({c["provenance"]["code_commit"]
                                                                       for c in cells.values()})}
    f.write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k not in ("table", "beside")}, indent=1))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out")
    p.add_argument("--values", default=str(HERE.parent / "data" / "recovery_values"))
    p.add_argument("--cell", nargs=2, type=int)
    p.add_argument("--summary", action="store_true")
    p.add_argument("--time", nargs=2, type=int)
    a = p.parse_args()
    if a.time:
        t = time.perf_counter()
        simulate(3, a.time[1], a.time[0], 1)
        print(json.dumps({"episodes": a.time[0], "delay_ms": a.time[1], "wall_s": time.perf_counter() - t}))
    elif a.cell:
        cell(Path(a.out), a.values, *a.cell)
    elif a.summary:
        summary(Path(a.out))


if __name__ == "__main__":
    main()
