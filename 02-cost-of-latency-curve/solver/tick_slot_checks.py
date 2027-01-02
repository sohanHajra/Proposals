"""The check on (D.5) in PREDICTIONS_tick.md (Deviations, 2026-12-27 evening), run once, into
results/tick_slot_models.json. Four slot models on the three build symbol days and the K3, K4, K5 settings."""

import hashlib
import json
import math
import sys
import time

import numpy as np

from msdp import core, tick
from run_checks import HERE, RESULTS, commit, plain
from tick_checks import D, K3_SET, K4_GRID, K5_X, MS, T

C = core.COUNTINGS
SLOTS = tick.SLOTS
DAYS = ("2026-10-01_BTCUSDT", "2026-11-01_BTCUSDT", "2026-10-01_MEUSDT")
SMALL = (1, 0.1, 0.01)
TOL = 1e-9


def sha256(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def readings(d):
    law = {int(k): float(c) for k, c in d["jump_law_half_ticks"]}
    return {"one_tick": (d["tick"], tick.ONE_STEP),
            "same_variance": (d["sigma_per_sqrt_s"] / math.sqrt(d["lam_per_s"]), tick.ONE_STEP),
            "measured_jumps": (d["tick"] / 2, law)}


def inside(v):
    return -TOL <= v <= 1 + TOL


def build_days():
    out, inputs = {}, []
    for name in DAYS:
        f = HERE.parent / "results" / "tick" / f"{name}.json"
        inputs.append({"file": f"results/tick/{f.name}", "sha256": sha256(f)})
        d = json.loads(f.read_text())
        delta, mu, lam, sig = d["delta"], d["mu_buy_per_s"], d["lam_per_s"], d["sigma_per_sqrt_s"]
        day = {}
        for rname, (h, j) in readings(d).items():
            per = {}
            for s in SLOTS:
                t0 = time.time()
                rows = {}
                for ms in MS + SMALL[1:]:
                    sol = tick.solve(h, delta, mu, lam, ms / 1000, T, j, slots=s)
                    row = {"lc": sol.lc, "lc_plain": sol.lc_plain, "h0": sol.h0, "hbar": sol.hbar}
                    if ms in MS:
                        row["brownian_premia_lc"] = {c: tick.brownian_policy_lc(sig, h, delta, mu, lam, ms / 1000, T,
                                                                                c, j, slots=s) for c in C}
                    rows[str(ms)] = row
                six = [rows[str(ms)] for ms in MS]
                small = [rows[str(ms)]["lc"]["section3"] for ms in SMALL]
                per[s] = {"by_delay": rows,
                          "negative": {c: sum(r["lc"][c] < -TOL for r in six) for c in C},
                          "outside_0_1": {c: sum(not inside(r["lc"][c]) for r in six) for c in C},
                          "monotone": {c: bool(np.all(np.diff([r["lc"][c] for r in six]) >= -TOL)) for c in C},
                          "small_delays_ms": list(SMALL), "lc_small": small,
                          "to_zero": bool(abs(small[0]) > abs(small[1]) > abs(small[2]) and small[2] < 1e-3),
                          "seconds": round(time.time() - t0, 1)}
                print(name, rname, s, per[s]["negative"], [round(x, 6) for x in small], per[s]["seconds"], flush=True)
            day[rname] = per
        out[name] = {"delta": delta, "mu": mu, "lam": lam, "q": {k: tick.cross_chance(h, delta, j)
                                                                 for k, (h, j) in readings(d).items()},
                     "readings": day}
    return out, inputs


def finest():
    """h0 against (D.5) as dt -> 0, down to 0.001 ms where the jump law is one step."""
    rows = []
    for name in DAYS:
        d = json.loads((HERE.parent / "results" / "tick" / f"{name}.json").read_text())
        for rname, (h, j) in readings(d).items():
            grid = (1, 0.1, 0.01, 0.001) if rname != "measured_jumps" else (1, 0.1, 0.01)
            for s in SLOTS:
                gap = [1 - tick.solve(h, d["delta"], d["mu_buy_per_s"], d["lam_per_s"], ms / 1000, T, j, slots=s
                                      ).h0["section3"] / tick.hbar(d["delta"], d["mu_buy_per_s"], d["lam_per_s"],
                                                                   tick.cross_chance(h, d["delta"], j), T)
                       for ms in grid]
                g3 = gap[:3]
                rows.append({"day": name, "reading": rname, "slots": s, "dt_ms": list(grid), "one_minus_h0_over_hbar": gap,
                             "converges": bool(abs(g3[0]) > abs(g3[1]) > abs(g3[2]) and abs(g3[2]) < 1e-3)})
                print("finest", name, rname, s, [f"{x:.3g}" for x in gap], flush=True)
    return rows


def k_checks(s):
    k3, k3_vals = [], []
    for lam, hd, mu in K3_SET:
        sols = [tick.solve(hd * D, D, mu, lam, ms / 1000, T, slots=s) for ms in SMALL]
        lc = [x.lc["section3"] for x in sols]
        k3_vals += [x.lc[c] for x in sols for c in C]
        k3.append({"lam": lam, "h_over_delta": hd, "mu": mu, "q": sols[0].q, "lc": lc,
                   "pass": bool(lc[0] > lc[1] > lc[2] and lc[2] < 1e-3)})
    k4, k4_vals = [], []
    for lam, hd, mu in K4_GRID:
        sols = [tick.solve(hd * D, D, mu, lam, ms / 1000, T, slots=s) for ms in MS]
        lc = [x.lc["section3"] for x in sols]
        k4_vals += [x.lc[c] for x in sols for c in C]
        k4.append({"lam": lam, "h_over_delta": hd, "mu": mu, "q": sols[0].q, "lc": lc,
                   "pass": bool(np.all(np.diff(lc) >= -TOL))})
    dt, lam = 0.5, 3.5
    sols = [tick.solve(1.0 * D, D, x / dt, lam, dt, T, slots=s) for x in K5_X]
    lc5 = {c: [x.lc[c] for x in sols] for c in C}
    i0 = K5_X.index(0.99)
    step = max(abs(lc5[c][i + 1] - lc5[c][i]) for c in C for i in (i0, i0 + 1))
    k5_vals = [v for c in C for v in lc5[c]]
    k5 = {"mu_dt": list(K5_X), "q": sols[0].q, "lc": lc5, "largest_step_0.99_to_1.01": step,
          "pass": bool(all(np.isfinite(v) and 0.0 <= v <= 1.0 for v in k5_vals) and step < 0.01)}
    vals = k3_vals + k4_vals + k5_vals
    res = {"K3": {"rows": k3, "pass": all(r["pass"] for r in k3)},
           "K4": {"rows": k4, "failing": [r for r in k4 if not r["pass"]], "pass": all(r["pass"] for r in k4)},
           "K5": k5, "lc_min": min(vals), "lc_max": max(vals),
           "outside_0_1": sum(not inside(v) for v in vals), "cells": len(vals)}
    print("K", s, {k: res[k]["pass"] for k in ("K3", "K4", "K5")}, res["outside_0_1"], res["lc_min"], flush=True)
    return res


def verdict(days, conv, ks, s):
    cells = [days[n]["readings"][r][s] for n in DAYS for r in days[n]["readings"]]
    i = all(sum(c["outside_0_1"].values()) == 0 for c in cells) and \
        all(inside(v) for c in cells for v in c["lc_small"]) and ks[s]["outside_0_1"] == 0
    ii = all(c["to_zero"] for c in cells) and ks[s]["K3"]["pass"]
    iii = all(r["converges"] for r in conv if r["slots"] == s)
    return {"i_lc_in_0_1": i, "ii_to_zero_and_K3": ii, "iii_converges_to_d5": iii, "meets_all": i and ii and iii}


def main():
    c0 = commit()
    if c0.endswith("+changes"):
        sys.exit(f"uncommitted solver code: {c0}")
    days, inputs = build_days()
    conv = finest()
    ks = {s: k_checks(s) for s in SLOTS}
    v = {s: verdict(days, conv, ks, s) for s in SLOTS}
    stands = v["first_passage"]["meets_all"]
    out = {"criteria": "PREDICTIONS_tick.md, Deviations 2026-12-27 evening",
           "verdict": {"by_model": v, "d5_stands_as_briefed": stands,
                       "path_model_meets_all": v["path"]["meets_all"]},
           "build_days": days, "finest": conv, "k_checks": ks,
           "provenance": {"code_commit": c0, "inputs": [], "from_results": inputs}}
    (RESULTS / "tick_slot_models.json").write_text(json.dumps(out, indent=1, default=plain, ensure_ascii=False) + "\n")
    print(json.dumps(out["verdict"], default=plain))


if __name__ == "__main__":
    main()
