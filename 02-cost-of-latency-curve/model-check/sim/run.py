"""Exact dynamic program, Monte Carlo batches and their summary.

    python sim/run.py dp                         # results/dp.json
    python sim/run.py mc [--worker K --workers M --budget SECONDS]
    python sim/run.py aggregate                  # results/mc.json and results/runs.json

mc skips batches already on disk, so it can be stopped and rerun. Each batch has its own seed,
so the totals don't depend on how the batches were split between workers.
"""

import argparse
import datetime as dtm
import json
import math
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from mc import N_FIXED, run_batch  # noqa: E402
from model import corollary1, dp, load_config  # noqa: E402

RESULTS = HERE.parent / "results"
BATCHES = RESULTS / "batches"
ARMS = ["C", "D0e", "D0b", "L"]
KINDS = {"eval": 0, "select": 1, "rerun": 2}


def c_grid(cfg):
    g = cfg["d1_c_grid"]
    return np.round(np.arange(g["start"], g["stop"] + g["step"] / 2, g["step"]), 10)


def n_slots(T, dt):
    n = T / dt
    assert abs(n - round(n)) < 1e-9
    return int(round(n))


def commit():
    p = subprocess.run(["git", "-C", str(HERE), "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
    dirty = subprocess.run(["git", "-C", str(HERE), "status", "--porcelain", "--", "."], capture_output=True, text=True)
    return p.stdout.strip() + ("+changes" if dirty.stdout.strip() else "")


def cmd_dp(cfg, p):
    out = {"literal": {}, "one_more_slot": {}, "corollary1": {}, "shading_last": {}}
    g = cfg["fig7_dt_ms"]
    # only delays that split T into whole slots
    grid = [ms for ms in range(g["start"], g["stop"] + 1, g["step"]) if (p["T"] * 1000) % ms == 0]
    for ms in sorted(set(grid) | set(cfg["dt_ms"])):
        dt = ms / 1000.0
        n = n_slots(p["T"], dt)
        h, u = dp(n, dt, p["delta"], p["mu"], p["sigma"])
        out["literal"][str(ms)] = (p["hbar"] - h[0]) / p["hbar"]
        # Figures 5 to 7 line up with one more slot, the zero value placed at t = T
        h2, _ = dp(n + 1, dt, p["delta"], p["mu"], p["sigma"])
        out["one_more_slot"][str(ms)] = (p["hbar"] - h2[0]) / p["hbar"]
        out["corollary1"][str(ms)] = float(corollary1(dt, p["delta"], p["sigma"]))
        if n > 1:
            out["shading_last"][str(ms)] = (p["delta"] - u[-1]) / (p["sigma"] * math.sqrt(dt))
    out["hbar"] = p["hbar"]
    out["sigma_per_second"] = p["sigma"]
    out["commit"] = commit()
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "dp.json").write_text(json.dumps(out, indent=1))
    print("wrote results/dp.json")


def units(cfg):
    out = []
    nb = cfg["paths"] // cfg["batch"]
    ns = cfg["selection_paths"] // cfg["batch"]
    # smallest dt last, so a short budget still finishes whole points
    for i, ms in sorted(enumerate(cfg["dt_ms"]), key=lambda x: -x[1]):
        for b in range(ns):
            out.append(("select", i, ms, b))
        for b in range(nb):
            out.append(("eval", i, ms, b))
    # a second million with new seeds where a reading sat on the edge of an interval
    for i, ms in enumerate(cfg["dt_ms"]):
        if ms in cfg.get("rerun_dt_ms", []):
            for b in range(nb):
                out.append(("rerun", i, ms, b))
    return out


def batch_file(kind, ms, b):
    return BATCHES / kind / f"dt{ms:g}ms" / f"b{b:02d}.json"


def cmd_mc(cfg, p, worker, workers, budget):
    cs = c_grid(cfg)
    start = time.time()
    pegs = {}
    for k, (kind, i, ms, b) in enumerate(units(cfg)):
        if k % workers != worker:
            continue
        f = batch_file(kind, ms, b)
        if f.exists():
            continue
        if time.time() - start > budget:
            print("budget used, stopping")
            return
        dt = ms / 1000.0
        n = n_slots(p["T"], dt)
        if ms not in pegs:
            pegs[ms] = dp(n, dt, p["delta"], p["mu"], p["sigma"])[1]
        rng = np.random.default_rng(np.random.SeedSequence([cfg["seed"], KINDS[kind], i, b]))
        t0 = time.time()
        tot, tot2, gap, gap2, gapL = run_batch(rng, cfg["batch"], n, dt, p["delta"], p["mu"], p["sigma"], pegs[ms], cs)
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps({
            "kind": kind, "dt_ms": ms, "batch": b, "paths": cfg["batch"],
            "seed": [cfg["seed"], KINDS[kind], i, b], "commit": commit(),
            "finished": dtm.datetime.now(dtm.timezone.utc).isoformat(timespec="seconds"),
            "seconds": round(time.time() - t0, 1),
            "total": tot.tolist(), "total2": tot2.tolist(), "gap": gap.tolist(), "gap2": gap2.tolist(),
            "gapL": gapL.tolist(),
        }))
        print(f"{kind} {ms} ms batch {b}: {time.time() - t0:.0f} s")


def _sum(files, key):
    return np.sum([np.array(json.loads(f.read_text())[key]) for f in files], axis=0)


def cmd_aggregate(cfg, p):
    cs = c_grid(cfg)
    names = ARMS + [f"D1 c={c:g}" for c in cs]
    hbar = p["hbar"]
    out = {"hbar": hbar, "c_grid": cs.tolist(), "dt_ms": cfg["dt_ms"], "points": {}}
    runs = []
    for ms in cfg["dt_ms"]:
        point = {}
        for kind in KINDS:
            if kind == "rerun" and ms not in cfg.get("rerun_dt_ms", []):
                continue
            files = sorted((BATCHES / kind / f"dt{ms:g}ms").glob("b*.json"))
            want = (cfg["selection_paths"] if kind == "select" else cfg["paths"]) // cfg["batch"]
            if len(files) != want:
                raise SystemExit(f"{kind} {ms} ms has {len(files)} of {want} batches")
            for f in files:
                meta = json.loads(f.read_text())
                runs.append({k: meta[k] for k in ("kind", "dt_ms", "batch", "paths", "seed", "commit", "finished", "seconds")})
            N = sum(json.loads(f.read_text())["paths"] for f in files)
            tot, tot2, gap, gap2, gapL = (_sum(files, k) for k in ("total", "total2", "gap", "gap2", "gapL"))
            mean, gm = tot / N, gap / N
            gvar = gap2 / N - gm**2
            point[kind] = {"paths": N, "value": mean.tolist(),
                           "cost": (gm / hbar).tolist(), "cost_se": (np.sqrt(gvar / N) / hbar).tolist(),
                           "_gm": gm, "_gvar": gvar, "_cov": gapL / N - gm * gm[3]}
        sel, ev = point["select"], point["eval"]
        kstar = int(np.argmin(sel["_gm"][N_FIXED:]))
        a = N_FIXED + kstar
        N = ev["paths"]

        def ratio(i):
            gm, gv, cv = ev["_gm"], ev["_gvar"], ev["_cov"]
            r = gm[i] / gm[3]
            var = (gv[i] - 2 * r * cv[i] + r * r * gv[3]) / (N * gm[3] ** 2)
            return r, math.sqrt(max(var, 0.0))

        res = {"paths": N, "selection_paths": sel["paths"]}
        for i, nm in enumerate(ARMS):
            res[nm] = {"value": ev["value"][i], "cost": ev["cost"][i], "cost_se": ev["cost_se"][i]}
        res["D1"] = {"c": float(cs[kstar]), "cost": ev["cost"][a], "cost_se": ev["cost_se"][a],
                     "cost_by_c": ev["cost"][N_FIXED:], "cost_se_by_c": ev["cost_se"][N_FIXED:],
                     "selection_cost_by_c": sel["cost"][N_FIXED:]}
        r, se = ratio(a)
        res["D1_over_L"] = {"ratio": r, "se": se}
        for nm, i in (("D0e_over_L", 1), ("D0b_over_L", 2)):
            r, se = ratio(i)
            res[nm] = {"ratio": r, "se": se}
        dt = ms / 1000.0
        res["corollary1"] = float(corollary1(dt, p["delta"], p["sigma"]))
        n = n_slots(p["T"], dt)
        res["D0b_minus_C_exact"] = p["delta"] * (math.exp(-p["mu"] * p["T"]) - (1 - p["mu"] * dt) ** n)
        res["D0b_cost_exact"] = -res["D0b_minus_C_exact"] / hbar
        res["D1_over_shape"] = res["D1"]["cost"] / res["corollary1"]
        if "rerun" in point:
            rr = point["rerun"]
            res["rerun"] = {"paths": rr["paths"]}
            for nm, i in (("L", 3), ("D1", a), ("D0e", 1), ("D0b", 2)):
                res["rerun"][nm] = {"cost": rr["cost"][i], "cost_se": rr["cost_se"][i]}
            gm, gv, cv = rr["_gm"], rr["_gvar"], rr["_cov"]
            r = gm[a] / gm[3]
            var = (gv[a] - 2 * r * cv[a] + r * r * gv[3]) / (rr["paths"] * gm[3] ** 2)
            res["rerun"]["D1_over_L"] = {"ratio": r, "se": math.sqrt(max(var, 0.0))}
            res["rerun"]["D1_over_shape"] = rr["cost"][a] / res["corollary1"]
        out["points"][f"{ms:g}"] = res
    out["names"] = names
    (RESULTS / "mc.json").write_text(json.dumps(out, indent=1))
    (RESULTS / "runs.json").write_text(json.dumps(runs, indent=0))
    print("wrote results/mc.json and results/runs.json")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["dp", "mc", "aggregate"])
    ap.add_argument("--worker", type=int, default=0)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--budget", type=float, default=float("inf"))
    a = ap.parse_args()
    cfg, p = load_config()
    if a.what == "dp":
        cmd_dp(cfg, p)
    elif a.what == "mc":
        cmd_mc(cfg, p, a.worker, a.workers, a.budget)
    else:
        cmd_aggregate(cfg, p)


if __name__ == "__main__":
    main()
