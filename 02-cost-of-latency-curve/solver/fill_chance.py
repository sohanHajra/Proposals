"""Checks P1 to P8 in PREDICTIONS_fill_chance.md, run once.

    python fill_chance.py STEP     one step into .cache/fill_chance/
    python fill_chance.py report   results/fill_chance.json once every step is there
"""

import hashlib
import json
import math
import subprocess
import sys

import numpy as np
from scipy import stats

from msdp import arrivals, core, sim, table
from run_checks import (BATCH, DP_JSON, GS, GS_MS, HERE, RESULTS, SEED, TABLE, commit, log_uniform, plain,
                        unit_A1)

SEED_FC = 20261224
PATHS = 1_000_000
BASE = "5bdc36d"
TOP = HERE.parent.parent
C = core.COUNTINGS
MC_MS = [float(k) for k in json.loads(DP_JSON.read_text())["literal"]]

QUOTES = [
    {"page": "1074, Section 2.1", "text": "We assume that there are impatient buyers who arrive to the market according to a "
                                          "Poisson process with rate \u03bc."},
    {"page": "1076, Section 3", "text": "We assume that the probability that an impatient buyer arrives in any given time "
                                        "slot is \u03bc\u0394t, and that these arrivals occur independently of everything else. "
                                        "We assume that \u0394t < 1/\u03bc so that this probability is well defined."},
    {"page": "1085, endnote 12", "text": "Note that this is simply a discrete-time Bernoulli arrival process that is "
                                         "analogous to the the Poisson arrival process of \u00a72."},
    {"page": "1079, Section 4.3", "text": "impatient buyers arrive according to a Bernoulli process rather than a Poisson "
                                          "process, etc."},
    {"page": "1079, Lemma 2", "text": "This strategy achieves the value h_0^D(\u0394t) = \u03b4(1 \u2212 (1 \u2212 \u03bc\u0394t)^n)."},
    {"page": "1079, Section 4.3", "text": "for all 0 < \u0394t < 1/\u03bc, e^(\u2212\u03bcT\u2212(1/2)\u03bc\u00b2T\u0394t) \u2264 "
                                          "(1 \u2212 \u03bc\u0394t)^(T/\u0394t) \u2264 e^(\u2212\u03bcT)."},
]


def rng(k):
    return np.random.default_rng(np.random.SeedSequence([SEED_FC, k]))


def gs(dt, rule="per_slot"):
    return arrivals.solve(dt=dt, arrivals=rule, **GS)


def grp(r, mu_dt, n, rule):
    return arrivals.solve_groups(r, mu_dt, n, rule)


def check_P2():
    g = rng(2)
    ns = (20, 40, 100, 200, 1000, 10000)
    worst_a, worst_l2, worst_cur, cur_below = 0.0, 0.0, 0.0, True
    for _ in range(1000):
        n = int(g.choice(ns))
        x = log_uniform(g, 1e-4, 5.0)
        p = arrivals.buyer_chance(x, 1.0, "poisson")
        # compared in logs, since exp(-mu T) underflows at the larger points
        worst_a = max(worst_a, abs(math.expm1(n * math.log1p(-p) + x * n)))
        hbar = -math.expm1(-x * n)
        worst_l2 = max(worst_l2, abs(-math.expm1(n * math.log1p(-p)) / hbar - 1))
        if x < 1:
            d = n * math.log1p(-x) + x * n
            cur_below &= d < 0
            worst_cur = max(worst_cur, -math.expm1(d))
    rows = []
    for k in range(30):
        n = int(g.choice(ns))
        x = log_uniform(g, 1e-4, 5.0)
        sol = grp(1e-7, x, n, "poisson")
        want = {"figure6": 0.0, "section3": math.exp(-x * n) * math.expm1(x) / -math.expm1(-x * n)}
        rows.append({"n": n, "mu_dt": x, **{f"err_{c}": abs(sol.lc[c] - want[c]) for c in C}})
    worst_dp = max(max(r["err_section3"], r["err_figure6"]) for r in rows)
    return {"poisson_no_buyer_max_rel": worst_a, "lemma2_vs_hbar_max_rel": worst_l2,
            "per_slot_below_exp_everywhere": cur_below, "per_slot_no_buyer_max_rel_gap": worst_cur,
            "dp_rows": rows, "dp_worst_err": worst_dp,
            "pass": bool(worst_a <= 1e-12 and worst_l2 <= 1e-12 and cur_below and worst_dp <= 1e-5)}


def sim_point(pt, rule_dp, arr, seed):
    if "ms" in pt:
        sol = gs(pt["ms"] / 1000, rule_dp)
        a = dict(dt=pt["ms"] / 1000, delta=GS["delta"], mu=GS["mu"], sigma=GS["sigma"])
    else:
        sol = grp(pt["r"], pt["mu_dt"], pt["n"], rule_dp)
        a = dict(dt=1.0, delta=1.0, mu=pt["mu_dt"], sigma=pt["r"])
    c = pt["counting"]
    s = sim.simulate([SEED_FC, 3, seed], PATHS, sol.premia[c], a["dt"], a["delta"], a["mu"], a["sigma"], sol.hbar,
                     arrivals=arr)
    out = {**pt, "dp": sol.lc[c], "plain": s["a_plain"], "cv": s["a_cv"]}
    out["z_plain"] = (s["a_plain"][0] - sol.lc[c]) / s["a_plain"][1]
    out["z_cv"] = (s["a_cv"][0] - sol.lc[c]) / s["a_cv"][1]
    return out


def sim_set(pts, rule_dp, arr, seed0):
    rows = [sim_point(p, rule_dp, arr, seed0 + k) for k, p in enumerate(pts)]
    zs = [r["z_cv"] for r in rows]
    pval = float(1 - stats.chi2.cdf(sum(z * z for z in zs), len(zs)))
    mz = max(max(abs(r["z_plain"]), abs(r["z_cv"])) for r in rows)
    return {"rows": rows, "max_abs_z": mz, "chi2_p_cv": pval, "pass": bool(mz <= 3 and pval >= 0.01)}


def check_P3():
    P3a = sim_set([{"ms": 500, "counting": "section3"}, {"ms": 500, "counting": "figure6"},
                   {"r": 0.2, "mu_dt": 0.8, "n": 20, "counting": "section3"},
                   {"r": 0.2, "mu_dt": 1.5, "n": 20, "counting": "section3"},
                   {"r": 1.0, "mu_dt": 3.0, "n": 40, "counting": "section3"},
                   {"r": 0.05, "mu_dt": 0.5, "n": 40, "counting": "section3"},
                   {"r": 0.1, "mu_dt": 1.2, "n": 40, "counting": "figure6"}], "poisson", "poisson", 100)
    P3b = sim_set([{"ms": 500, "counting": "section3"},
                   {"r": 0.2, "mu_dt": 0.8, "n": 20, "counting": "section3"},
                   {"r": 0.05, "mu_dt": 0.5, "n": 40, "counting": "section3"},
                   {"r": 0.1, "mu_dt": 0.95, "n": 40, "counting": "figure6"}], "per_slot", "per_slot", 200)
    P3c = [sim_point({"ms": 500, "counting": "section3"}, "per_slot", "poisson", 300),
           sim_point({"r": 0.2, "mu_dt": 0.8, "n": 20, "counting": "section3"}, "per_slot", "poisson", 301)]
    P3c = {"rows": P3c, "z_goldman_500": P3c[0]["z_cv"], "z_r02_mudt08_n20": P3c[1]["z_cv"],
           "pass": bool(abs(P3c[1]["z_cv"]) > 3)}
    # D1, Goldman 500 ms, Section 3, from the same seeds as run_checks
    sol = core.solve(dt=0.5, **GS)
    acc, acc2 = np.zeros(5), np.zeros(5)
    for b in range(PATHS // BATCH):
        a1, a2 = sim.simulate_batch([SEED, 1, 2, 10], b, BATCH, sol.premia["section3"], 0.5, GS["delta"], GS["mu"],
                                    GS["sigma"])
        acc += a1
        acc2 += a2
    s = sim.summarize(acc, acc2, PATHS, sol.hbar)
    stored = json.loads((RESULTS / "checks.json").read_text())["checks"]["D1"]["rows"][2]
    keys = ("a_plain", "a_cv", "b_plain", "b_cv", "b_minus_a")
    same = stored["point"] == "goldman 500 ms" and all(list(s[k]) == list(stored[k]) for k in keys)
    P3d = {"identical": bool(same), "pass": bool(same)}
    return {"P3a": P3a, "P3b": P3b, "P3c": P3c, "P3d": P3d}


def check_P4():
    rows = []
    for ms in MC_MS:
        a, b = gs(ms / 1000, "poisson"), gs(ms / 1000)
        rows.append({"ms": ms, **{f"gap_{c}": a.lc[c] - b.lc[c] for c in C},
                     **{f"rel_{c}": (a.lc[c] - b.lc[c]) / b.lc[c] for c in C},
                     **{f"lc_{c}": b.lc[c] for c in C}, **{f"lc_poisson_{c}": a.lc[c] for c in C}})
    ok_a = all(rows[k][f"gap_{c}"] > 0 for k in range(len(rows)) for c in C) and all(
        rows[k + 1][f"gap_{c}"] > rows[k][f"gap_{c}"] for k in range(len(rows) - 1) for c in C)
    at = {str(int(r["ms"])): r for r in rows if r["ms"] in (250.0, 500.0)}
    P4a = {"rows": rows, "at_250": at["250"], "at_500": at["500"], "pass": bool(ok_a)}
    rs = (0.01, 0.05, 0.1, 0.2, 0.4, 1.0, 2.0, 5.0)
    xs = (0.01, 0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 0.9, 0.99)
    grid, above, ok_b = [], [], True
    for n in (20, 40, 100):
        for r in rs:
            for x in xs:
                a, b = grp(r, x, n, "poisson"), grp(r, x, n, "per_slot")
                row = {"n": n, "r": r, "mu_dt": x, **{f"gap_{c}": a.lc[c] - b.lc[c] for c in C},
                       **{f"lc_{c}": b.lc[c] for c in C}}
                ok_b &= all(row[f"gap_{c}"] > 0 for c in C)
                grid.append(row)
            for x in (1.0, 1.5, 2.0, 3.0, 5.0):
                a = grp(r, x, n, "poisson")
                above.append({"n": n, "r": r, "mu_dt": x, **{f"lc_poisson_{c}": a.lc[c] for c in C}})
    worst = {}
    for n in (20, 40, 100):
        g = [x for x in grid if x["n"] == n]
        for c in C:
            m = max(g, key=lambda x: x[f"gap_{c}"])
            worst[f"{n}_{c}"] = {"gap": m[f"gap_{c}"], "r": m["r"], "mu_dt": m["mu_dt"]}
    worst_le_half = {}
    for n in (20, 40, 100):
        for c in C:
            worst_le_half[f"{n}_{c}"] = max(x[f"gap_{c}"] for x in grid if x["n"] == n and x["mu_dt"] <= 0.5)
    P4b = {"grid": grid, "poisson_at_or_above_1": above, "largest_gap": worst,
           "largest_gap_mu_dt_up_to_half": worst_le_half,
           "min_gap": min(x[f"gap_{c}"] for x in grid for c in C), "pass": bool(ok_b)}
    return {"P4a": P4a, "P4b": P4b}


def check_P5():
    rows, ok = [], True
    for n in (20, 40, 100):
        for r in (0.01, 0.05, 0.1, 0.2, 0.4, 1.0, 2.0, 5.0):
            v = {rule: [grp(r, x, n, rule).lc for x in (1 - 2e-9, 1 - 1e-9, 1.0)]
                 for rule in ("per_slot_below_1", "poisson")}
            for c in C:
                b = [d[c] for d in v["per_slot_below_1"]]
                a = [d[c] for d in v["poisson"]]
                jump, near = b[2] - b[1], abs(b[1] - b[0])
                a_move = max(abs(a[2] - a[1]), abs(a[1] - a[0]))
                good = abs(jump) > 1e-6 and abs(jump) > 1000 * near and a_move <= 1e-6
                ok &= good
                rows.append({"n": n, "r": r, "counting": c, "jump": jump, "near_change": near,
                             "poisson_change": a_move, "ok": good})
    js = [abs(x["jump"]) for x in rows]
    return {"rows": rows, "smallest_jump": min(js), "largest_jump": max(js),
            "largest_poisson_change": max(x["poisson_change"] for x in rows), "pass": bool(ok)}


P6_MS = (500, 100, 10, 1, 0.1, 0.01)


def unit_P6(ms, rule):
    sol = gs(ms / 1000, rule)
    tag = "lc_poisson" if rule == "poisson" else "lc"
    return {"ms": ms, **{f"{tag}_{c}": sol.lc[c] for c in C}, "closed_form": float(core.closed_form_lc(sol.r))}


def check_P6(rows):
    out, ok = {"rows": rows}, True
    for c in C:
        gap = np.array([abs(r[f"lc_poisson_{c}"] - r[f"lc_{c}"]) for r in rows])
        rel = gap / np.array([r[f"lc_{c}"] for r in rows])
        tail = rows[3:]
        slope = float(np.polyfit(np.log([r["ms"] for r in tail]), np.log(gap[3:]), 1)[0])
        to1 = [abs(r[f"lc_poisson_{c}"] / r["closed_form"] - 1) for r in tail]
        res = {"gap": gap.tolist(), "rel": rel.tolist(), "slope_small_dt": slope, "ratio_minus_1": to1,
               "gap_falls": bool(np.all(np.diff(gap) < 0)), "rel_falls": bool(np.all(np.diff(rel) < 0)),
               "slope_ok": bool(0.8 <= slope <= 1.2), "toward_1": bool(to1[0] > to1[1] > to1[2])}
        ok &= res["gap_falls"] and res["rel_falls"] and res["slope_ok"] and res["toward_1"]
        out[c] = res
    out["pass"] = bool(ok)
    return out


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def at_base(rel):
    return hashlib.sha256(subprocess.run(["git", "-C", str(TOP), "show", f"{BASE}:{rel}"], capture_output=True,
                                         check=True).stdout).hexdigest()


def check_P7():
    core_rel = "02-cost-of-latency-curve/solver/msdp/core.py"
    P7a = sha(TOP / core_rel) == at_base(core_rel)
    P7b = unit_A1()
    ls = subprocess.run(["git", "-C", str(TOP), "ls-tree", "-r", "--name-only", BASE], capture_output=True, text=True,
                        check=True).stdout.splitlines()
    watch = [f for f in ls if f.startswith(("02-cost-of-latency-curve/solver/results/",
                                            "02-cost-of-latency-curve/model-check/results/"))
             or f.endswith("/PREDICTIONS.md") or f.endswith("PREREGISTRATION.md")]
    changed = [f for f in watch if sha(TOP / f) != at_base(f)]
    tab = table.Table(TABLE)
    v = float(tab.lc(GS["sigma"], GS["delta"], GS["mu"], 0.1, GS["T"])[0])
    P7c = {"files": len(watch), "changed": changed, "table_loads": math.isfinite(v),
           "pass": bool(not changed and math.isfinite(v))}
    same = True
    for ms in GS_MS:
        a, b = arrivals.solve(dt=ms / 1000, **GS), core.solve(dt=ms / 1000, **GS)
        same &= a.lc == b.lc and a.h0 == b.h0 and all(np.array_equal(a.premia[c], b.premia[c]) for c in C)
    return {"P7a": {"core_identical": bool(P7a), "pass": bool(P7a)},
            "P7b": {k: P7b[k] for k in ("identical_bytes", "identical_values", "values_compared", "pass")},
            "P7c": P7c, "P7d": {"identical": bool(same), "pass": bool(same)}}


def check_P8():
    tab = table.Table(TABLE)
    g = rng(8)
    rows, worst = [], 0.0
    for k in range(200):
        n = int(g.choice(table.NS))
        c = C[k % 2]
        r = log_uniform(g, 1e-3, 50.0)
        pn = log_uniform(g, table.MUT_MIN, table.muT_max(n))
        p = pn / n
        x = -math.log1p(-p)
        t = float(arrivals.lc_from_table(tab, r, x, n, c)[0])
        d = grp(r, x, n, "poisson").lc[c]
        e = abs(t - d) / max(1e-3 * abs(d), 1e-5)
        worst = max(worst, e)
        rows.append({"n": n, "counting": c, "r": r, "mu_dt": x, "table": t, "direct": d, "err_over_allowed": e})
    return {"rows": rows, "worst_err_over_allowed": worst, "largest_mu_dt": max(x["mu_dt"] for x in rows),
            "pass": bool(worst <= 1.0)}


UNITS = HERE / ".cache" / "fill_chance"
STEPS = {"P2": check_P2, "P3": check_P3, "P4": check_P4, "P5": check_P5, "P7": check_P7, "P8": check_P8,
         **{f"P6_{ms:g}_{rule}": (lambda ms=ms, rule=rule: unit_P6(ms, rule)) for ms in P6_MS
            for rule in ("per_slot", "poisson")}}


def run(name):
    c0 = commit()
    if c0.endswith("+changes"):
        sys.exit(f"uncommitted solver code: {c0}")
    UNITS.mkdir(parents=True, exist_ok=True)
    out = STEPS[name]()
    (UNITS / f"{name}.json").write_text(json.dumps({"commit": c0, "out": out}, default=plain, ensure_ascii=False))


def report():
    raw = {k: json.loads((UNITS / f"{k}.json").read_text()) for k in STEPS}
    commits = {v["commit"] for v in raw.values()}
    if len(commits) != 1:
        sys.exit(f"steps come from more than one commit: {sorted(commits)}")
    checks = {"P1": {"quotes": QUOTES, "pass": None}, "P2": raw["P2"]["out"]}
    for k in ("P3", "P4", "P7"):
        checks.update(raw[k]["out"])
    checks["P5"] = raw["P5"]["out"]
    checks["P6"] = check_P6([{**raw[f"P6_{ms:g}_per_slot"]["out"], **raw[f"P6_{ms:g}_poisson"]["out"]}
                             for ms in P6_MS])
    checks["P8"] = raw["P8"]["out"]
    checks = {k: checks[k] for k in sorted(checks)}
    names = [k for k in checks if k != "P1"]
    out = {"checks": checks, "passed": [k for k in names if checks[k]["pass"]],
           "failed": [k for k in names if not checks[k]["pass"]],
           "provenance": {"code_commit": commits.pop(), "inputs": []}}
    (RESULTS / "fill_chance.json").write_text(json.dumps(out, indent=1, default=plain, ensure_ascii=False) + "\n")
    print(json.dumps({"passed": out["passed"], "failed": out["failed"]}))


if __name__ == "__main__":
    if len(sys.argv) != 2 or (sys.argv[1] != "report" and sys.argv[1] not in STEPS):
        sys.exit(f"usage: python fill_chance.py STEP|report, steps {list(STEPS)}")
    report() if sys.argv[1] == "report" else run(sys.argv[1])
