"""Follow up on the two checks that failed, B2 and B5. Written after reading results/checks.json, so descriptive only.

1. Where B2 fails: for every B2 point and counting, the steps where LC or LC - LC0 falls, with r and LC there.
2. Code or model: the solver's own policy simulated at two B2 points where LC falls and at the three B5 long
   horizon points, 200,000 paths each. Rule, set before running: within three standard errors of the solver
   (second estimate in sim.summarize) counts as the solver being right about its own model there.

    python followup.py      # results/followup.json
"""

import json
import math

import numpy as np

from msdp import core, sim
from run_checks import B2_MS, RESULTS, SEED, b2_points, commit

PATHS = 200_000


def where_b2():
    out = []
    for pt in b2_points():
        args = {k: pt[k] for k in ("sigma", "delta", "mu", "T")}
        sols = [core.solve(dt=ms / 1000, **args) for ms in B2_MS]
        for c in core.COUNTINGS:
            lc = np.array([s.lc[c] for s in sols])
            lat = lc - np.array([core.lc0(args["mu"], ms / 1000, args["T"], c) for ms in B2_MS])
            for name, v in (("lc", lc), ("latency_part", lat)):
                k = np.where(np.diff(v) < -1e-12)[0]
                if len(k):
                    out.append({"point": pt["name"], "counting": c, "series": name, "falls": int(len(k)),
                                "min_r_at_shorter_delay": float(min(sols[i].r for i in k)),
                                "min_lc_at_shorter_delay": float(lc[k].min()),
                                "largest_fall": float(-np.diff(v)[k].min())})
    return out


def simulated(label, sigma, delta, mu, dt, T, seed):
    sol = core.solve(sigma, delta, mu, dt, T)
    s = sim.simulate([SEED, 50, seed], PATHS, sol.premia["section3"], dt, delta, mu, sigma, sol.hbar)
    m, se = s["a_cv"]
    return {"case": label, "r": sol.r, "n": sol.n, "mu_dt": sol.mu_dt, "solver": sol.lc["section3"],
            "simulated": m, "se": se, "z": (m - sol.lc["section3"]) / se, "agrees": abs(m - sol.lc["section3"]) <= 3 * se}


def main():
    rows = where_b2()
    pts = {p["name"]: p for p in b2_points()}
    p1 = {k: pts["random 1"][k] for k in ("sigma", "delta", "mu", "T")}
    sims = [simulated("B2 random 1 at 4 ms", dt=0.004, seed=1, **p1),
            simulated("B2 random 1 at 500 ms", dt=0.5, seed=2, **p1)]
    for k, n in enumerate((100, 1000, 10000)):
        sims.append(simulated(f"B5 r 0.05, mu dt 0.01, n {n}", 0.05, 1.0, 0.01, 1.0, float(n), seed=3 + k))
    lat = [r for r in rows if r["series"] == "latency_part"]
    plain = [r for r in rows if r["series"] == "lc"]
    out = {"b2_steps": rows,
           "b2_points_where_latency_part_falls": len({r["point"] for r in lat}),
           "b2_latency_part_min_r": min(r["min_r_at_shorter_delay"] for r in lat),
           "b2_latency_part_min_lc": min(r["min_lc_at_shorter_delay"] for r in lat),
           "b2_latency_part_largest_fall": max(r["largest_fall"] for r in lat),
           "b2_lc_min_r": min(r["min_r_at_shorter_delay"] for r in plain),
           "b2_lc_largest_fall": max(r["largest_fall"] for r in plain),
           "simulated": sims, "all_agree": all(s["agrees"] for s in sims),
           "max_abs_z": max(abs(s["z"]) for s in sims),
           "provenance": {"code_commit": commit(), "inputs": []}}
    (RESULTS / "followup.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k not in ("b2_steps", "simulated")}, indent=1))


if __name__ == "__main__":
    main()
