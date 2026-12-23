"""Every check in PREDICTIONS.md, in units that can be run a few at a time.

    python run_checks.py table [--budget S] [--worker K --workers M]   cache rows, then the table once all exist
    python run_checks.py units [--budget S] [--only PREFIX]
    python run_checks.py report                results/checks.json and results/perf.json, exit 1 on a failure

Finished units sit in .cache/units/ with the commit they ran at; report refuses a mix of commits.
"""

import argparse
import json
import math
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import mpmath as mp
import numpy as np
from numba import njit
from scipy import stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from msdp import core, sim, table  # noqa: E402
from msdp.core import _rhs  # noqa: E402

MC_SIM = HERE.parent / "model-check" / "sim"
DP_JSON = HERE.parent / "model-check" / "results" / "dp.json"
RESULTS = HERE / "results"
TABLE = RESULTS / "table" / "lc_table"
CACHE = HERE / ".cache"
UNITS = CACHE / "units"
ROWS = CACHE / "rows"
SEED = 20261223
PATHS = 1_000_000
BATCH = 100_000
NS = table.NS
COUNTINGS = core.COUNTINGS


def goldman():
    cfg = json.loads((MC_SIM / "config.json").read_text())["parameters"]
    return dict(sigma=cfg["sigma_daily"] / math.sqrt(cfg["trading_day_seconds"]), delta=cfg["delta"],
                mu=cfg["mu_per_minute"] / 60.0, T=cfg["T"])


GS = goldman()
GS_MS = (1, 10, 50, 100, 250, 500)


def commit():
    top = HERE.parent.parent
    p = subprocess.run(["git", "-C", str(top), "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
    paths = ["02-cost-of-latency-curve/solver", "02-cost-of-latency-curve/model-check/sim",
             ":!02-cost-of-latency-curve/solver/results"]
    d = subprocess.run(["git", "-C", str(top), "status", "--porcelain", "--"] + paths,
                       capture_output=True, text=True)
    return p.stdout.strip() + ("+changes" if d.stdout.strip() else "")


def plain(x):
    if isinstance(x, np.bool_):
        return bool(x)
    if isinstance(x, np.integer):
        return int(x)
    if isinstance(x, np.ndarray):
        return x.tolist()
    return float(x)


def log_uniform(rng, lo, hi):
    return float(math.exp(rng.uniform(math.log(lo), math.log(hi))))


def lc0g(mu_dt, n, c):
    return table.lc0_groups(mu_dt, n, c)


def nondecreasing(v, tol):
    v = np.asarray(v)
    return bool(np.all(np.diff(v) >= -tol))


# ---- A ----

def unit_A1():
    sys.path.insert(0, str(MC_SIM))
    import run as mc_run
    from model import load_config
    cfg, p = load_config()
    tmp = Path(tempfile.mkdtemp())
    keep = mc_run.RESULTS
    mc_run.RESULTS = tmp
    try:
        mc_run.cmd_dp(cfg, p)
    finally:
        mc_run.RESULTS = keep
    new = json.loads((tmp / "dp.json").read_text())
    old = json.loads(DP_JSON.read_text())
    new_c, old_c = new.pop("commit"), old.pop("commit")
    # same text once the commit field is blanked in both
    same_bytes = ((tmp / "dp.json").read_text().replace(f'"commit": "{new_c}"', '"commit": ""')
                  == DP_JSON.read_text().replace(f'"commit": "{old_c}"', '"commit": ""'))
    shutil.rmtree(tmp)
    nvals = sum(len(v) for v in old.values() if isinstance(v, dict))
    return {"identical_bytes": same_bytes, "identical_values": new == old, "values_compared": nvals,
            "stored_commit": old_c, "pass": bool(same_bytes and new == old)}


def unit_A2():
    old = json.loads(DP_JSON.read_text())
    rows = []
    for ms, key, c in ((1, "literal", "section3"), (500, "literal", "section3"), (500, "one_more_slot", "figure6")):
        v = core.lc(dt=ms / 1000, counting=c, **GS)
        rows.append({"ms": ms, "counting": c, "solver": v, "stored": old[key][str(ms)],
                     "rel": abs(v / old[key][str(ms)] - 1)})
    for ms in (1, 500):
        r = GS["sigma"] * math.sqrt(ms / 1000) / GS["delta"]
        v = float(core.closed_form_lc(r))
        rows.append({"ms": ms, "counting": "closed form", "solver": v, "stored": old["corollary1"][str(ms)],
                     "rel": abs(v / old["corollary1"][str(ms)] - 1)})
    return {"rows": rows, "max_rel": max(r["rel"] for r in rows), "pass": all(r["rel"] <= 1e-12 for r in rows)}


def unit_A3():
    old = json.loads(DP_JSON.read_text())
    bad = []
    for ms in old["literal"]:
        dt = float(ms) / 1000
        n = round(GS["T"] / dt)
        _, u = core.dp(n, dt, GS["delta"], GS["mu"], GS["sigma"])
        sol = core.solve(dt=dt, **GS)
        if not np.array_equal(u, sol.premia["section3"]):
            bad.append(f"premia {ms}")
        if ms in old["shading_last"] and sol.shading["section3"][-1] != old["shading_last"][ms]:
            bad.append(f"shading {ms}")
    return {"delays": len(old["literal"]), "mismatches": bad, "pass": not bad}


# ---- B ----

def unit_B1():
    ms_list = (500, 100, 10, 1, 0.1, 0.01)
    rows = []
    for ms in ms_list:
        sol = core.solve(dt=ms / 1000, **GS)
        cf = float(core.closed_form_lc(sol.r))
        rows.append({"ms": ms, "lc_section3": sol.lc["section3"], "lc_figure6": sol.lc["figure6"], "closed_form": cf,
                     "ratio": sol.lc["section3"] / cf})
    dec = all(all(rows[k + 1][f"lc_{c}"] < rows[k][f"lc_{c}"] for k in range(len(rows) - 1)) for c in COUNTINGS)
    gaps = [abs(1 - r["ratio"]) for r in rows if r["ms"] in (1, 0.1, 0.01)]
    toward = gaps[0] > gaps[1] > gaps[2]
    below = rows[-1]["lc_section3"] <= rows[-1]["closed_form"]
    return {"rows": rows, "strictly_falls": dec, "ratio_gap_1_0.1_0.01ms": gaps, "ratio_moves_to_1": toward,
            "below_closed_form_at_0.01ms": below, "pass": bool(dec and toward and below)}


B2_MS = (1, 2, 4, 5, 8, 10, 16, 20, 25, 40, 50, 80, 100, 125, 200, 250, 400, 500)


def b2_points():
    rng = np.random.default_rng(SEED)
    pts = [dict(GS, name="goldman")]
    for k in range(30):
        r1 = log_uniform(rng, 1e-3, 2.0)
        muT = log_uniform(rng, 1e-2, 19.0)
        pts.append(dict(sigma=r1 / math.sqrt(1e-3), delta=1.0, mu=muT / 10.0, T=10.0, name=f"random {k}"))
    return pts


def unit_B2():
    out = []
    latency_ok = True
    goldman_ok = True
    drops = []
    for pt in b2_points():
        args = {k: pt[k] for k in ("sigma", "delta", "mu", "T")}
        lcs = {c: [] for c in COUNTINGS}
        l0 = {c: [] for c in COUNTINGS}
        for ms in B2_MS:
            sol = core.solve(dt=ms / 1000, **args)
            for c in COUNTINGS:
                lcs[c].append(sol.lc[c])
                l0[c].append(core.lc0(args["mu"], ms / 1000, args["T"], c))
        for c in COUNTINGS:
            lat = np.array(lcs[c]) - np.array(l0[c])
            if not nondecreasing(lat, 1e-12):
                latency_ok = False
            d = np.diff(lcs[c])
            for k in np.where(d < -1e-12)[0]:
                drops.append({"point": pt["name"], "counting": c, "from_ms": B2_MS[k], "to_ms": B2_MS[k + 1],
                              "r_at_from": args["sigma"] * math.sqrt(B2_MS[k] / 1000) / args["delta"],
                              "lc_at_from": float(lcs[c][k]),
                              "lc_drop": float(d[k]), "lc0_drop": float(np.diff(l0[c])[k]),
                              "lc0_falls_too": bool(np.diff(l0[c])[k] < 0)})
            if pt["name"] == "goldman" and not nondecreasing(lcs[c], 1e-12):
                goldman_ok = False
        out.append({"point": pt["name"], "r_1ms": pt["sigma"] * math.sqrt(1e-3) / pt["delta"],
                    "muT": pt["mu"] * pt["T"], "lc_section3": lcs["section3"], "lc_figure6": lcs["figure6"]})
    explained = all(d["lc0_falls_too"] for d in drops)
    return {"delays_ms": B2_MS, "points": out, "latency_part_never_falls": latency_ok,
            "goldman_lc_never_falls": goldman_ok, "lc_drops": drops, "every_drop_has_lc0_falling": explained,
            "drop_count": len(drops), "pass": bool(latency_ok and goldman_ok)}


B3_MUT = (0.01, 1.0, 2.005, 10.0)


def unit_B3(n):
    rs = np.exp(np.linspace(math.log(1e-4), math.log(50.0), 60))
    rows = []
    ok = True
    for muT in B3_MUT:
        vals = {c: [] for c in COUNTINGS}
        for r in rs:
            sol = core.solve_groups(float(r), muT / n, n)
            for c in COUNTINGS:
                vals[c].append(sol.lc[c])
        for c in COUNTINGS:
            good = nondecreasing(vals[c], 1e-12)
            ok &= good
            rows.append({"muT": muT, "counting": c, "nondecreasing": good,
                         "worst_step": float(np.min(np.diff(vals[c]))), "lc_first": vals[c][0], "lc_last": vals[c][-1]})
    return {"n": n, "rows": rows, "pass": bool(ok)}


def unit_B4():
    rows = []
    ok = True
    for n in NS:
        for muT in B3_MUT:
            lat = {c: [] for c in COUNTINGS}
            for r in (1e-2, 1e-3, 1e-4, 1e-5, 1e-6):
                sol = core.solve_groups(r, muT / n, n)
                for c in COUNTINGS:
                    lat[c].append(sol.lc[c] - lc0g(muT / n, n, c))
            for c in COUNTINGS:
                v = np.array(lat[c])
                cf = core.closed_form_lc(np.array([1e-2, 1e-3, 1e-4, 1e-5, 1e-6]))
                nonneg = bool(np.all(v >= -1e-12))
                falls = bool(np.all(np.diff(v) < 0))
                bounded = bool(np.all(v[1:] <= 2 * cf[1:]))
                ok &= nonneg and falls and bounded
                rows.append({"n": n, "muT": muT, "counting": c, "latency_part": v.tolist(),
                             "over_closed_form": (v / cf).tolist(), "nonneg": nonneg, "falls": falls,
                             "within_2x_closed_form": bounded})
    return {"r": [1e-2, 1e-3, 1e-4, 1e-5, 1e-6], "rows": rows, "pass": bool(ok)}


def unit_B5():
    n = 1000
    spread = {c: [] for c in COUNTINGS}
    for r in (1e-2, 1e-4, 1e-6):
        lat = {c: [] for c in COUNTINGS}
        for muT in (0.01, 0.1, 1.0, 10.0):
            sol = core.solve_groups(r, muT / n, n)
            for c in COUNTINGS:
                lat[c].append(sol.lc[c] - lc0g(muT / n, n, c))
        for c in COUNTINGS:
            v = np.array(lat[c])
            spread[c].append(float((v.max() - v.min()) / v.mean()))
    spread_ok = all(spread[c][0] > spread[c][1] > spread[c][2] for c in COUNTINGS)

    horizon = {c: [] for c in COUNTINGS}
    for nn in (100, 1000, 10000):
        sol = core.solve_groups(0.05, 0.01, nn)
        for c in COUNTINGS:
            horizon[c].append(sol.lc[c])
    hz = {c: [abs(horizon[c][1] - horizon[c][0]), abs(horizon[c][2] - horizon[c][1])] for c in COUNTINGS}
    horizon_ok = all(hz[c][1] <= hz[c][0] / 10 for c in COUNTINGS)

    few = {c: [] for c in COUNTINGS}
    inside = True
    for muT in (1e-2, 1e-3, 1e-4, 1e-5):
        sol = core.solve_groups(0.05, muT / n, n)
        for c in COUNTINGS:
            few[c].append(sol.lc[c])
            inside &= lc0g(muT / n, n, c) <= sol.lc[c] <= 1.0
    fd = {c: np.abs(np.diff(few[c])).tolist() for c in COUNTINGS}
    few_ok = all(fd[c][k + 1] <= 0.2 * fd[c][k] for c in COUNTINGS for k in range(len(fd[c]) - 1))
    return {"spread_by_r_1e-2_1e-4_1e-6": spread, "spread_shrinks": spread_ok,
            "long_horizon_lc_n100_1000_10000": horizon, "long_horizon_diffs": hz, "long_horizon_settles": horizon_ok,
            "few_buyers_lc_muT_1e-2_to_1e-5": few, "few_buyers_diffs": fd, "few_buyers_settles": few_ok,
            "few_buyers_between_lc0_and_1": bool(inside),
            "pass": bool(spread_ok and horizon_ok and few_ok and inside)}


def unit_B6():
    rng = np.random.default_rng(np.random.SeedSequence([SEED, 6]))
    bases = [dict(GS, dt=0.1)]
    for _ in range(4):
        n = int(rng.choice(NS))
        r = log_uniform(rng, 1e-3, 5.0)
        muT = log_uniform(rng, 1e-2, n / 2)
        dt = 10.0 / n
        bases.append(dict(sigma=r / math.sqrt(dt), delta=1.0, mu=muT / 10.0, dt=dt, T=10.0))
    worst = 0.0
    for b in bases:
        ref = core.solve(**b).lc
        g = core.solve_groups(*[core.groups(**b)[k] for k in ("r", "mu_dt", "n")]).lc
        cases = [g]
        for a in (1e-3, 7.3, 1e4):
            cases.append(core.solve(**dict(b, sigma=b["sigma"] * a, delta=b["delta"] * a)).lc)
        for c in (1e-3, 0.37, 50.0):
            cases.append(core.solve(sigma=b["sigma"] / math.sqrt(c), delta=b["delta"], mu=b["mu"] / c,
                                    dt=b["dt"] * c, T=b["T"] * c).lc)
        for case in cases:
            for k in COUNTINGS:
                worst = max(worst, abs(case[k] - ref[k]))
    b = bases[0]
    held = core.solve(sigma=b["sigma"] / math.sqrt(2), delta=b["delta"], mu=b["mu"] / 2, dt=b["dt"] * 2, T=b["T"]).lc
    change = abs(held["section3"] - core.solve(**b).lc["section3"])
    return {"worst_change_under_scaling": worst, "T_held_fixed_change": change,
            "pass": bool(worst <= 1e-12 and change > 1e-6)}


def unit_B7():
    rng = np.random.default_rng(20261224)
    worst_upper, worst_lower, max_lc = -np.inf, np.inf, -np.inf
    bad = []
    for k in range(300):
        n = int(rng.choice(NS))
        r = log_uniform(rng, 1e-3, 50.0)
        muT = log_uniform(rng, 1e-3, table.muT_max(n))
        p = muT / n
        sol = core.solve_groups(r, p, n)
        d = sol.lc["section3"] - sol.lc["figure6"]
        bound = p / -math.expm1(-muT)
        worst_lower = min(worst_lower, d)
        worst_upper = max(worst_upper, d - bound)
        max_lc = max(max_lc, sol.lc["section3"], sol.lc["figure6"])
        finite = all(np.all(np.isfinite(sol.premia[c])) for c in COUNTINGS)
        if not (0 <= d <= bound + 1e-12) or max(sol.lc.values()) > 1 or not finite:
            bad.append({"k": k, "n": n, "r": r, "muT": muT, "gap": d, "bound": bound, "lc": sol.lc, "finite": finite})
    return {"points": 300, "min_gap": worst_lower, "max_gap_minus_bound": worst_upper, "max_lc": max_lc,
            "failures": bad, "pass": not bad}


def unit_B8():
    rows = []
    for r in (0.01, 0.05, 0.1, 0.2, 0.35):
        # r goes as sqrt(dt), so a step of h in log r is a step of 2h in log dt
        h = 1e-4
        fd = (math.log(core.closed_form_lc(r * math.exp(h / 2))) - math.log(core.closed_form_lc(r * math.exp(-h / 2)))) / (2 * h)
        rows.append({"r": r, "formula": float(core.closed_form_slope(r)), "difference": fd,
                     "gap": abs(float(core.closed_form_slope(r)) - fd)})
    dts = [ms / 1000 for ms in (10, 50, 100, 250, 500)]
    gs = {k: GS[k] for k in ("sigma", "delta", "mu")}
    dp_slope = {c: core.dp_slope(dts=dts, T=GS["T"], counting=c, **gs) for c in COUNTINGS}
    rs = [GS["sigma"] * math.sqrt(d) / GS["delta"] for d in dts]
    cf_fit = float(np.polyfit(np.log(dts), np.log(core.closed_form_lc(np.array(rs))), 1)[0])
    return {"rows": rows, "goldman_dp_slope_10_to_500ms": dp_slope, "goldman_closed_form_fit_10_to_500ms": cf_fit,
            "pass": all(r["gap"] <= 1e-6 for r in rows)}


# ---- C ----

C1_VARIANTS = {"grid_2x": dict(m=1441), "grid_4x": dict(m=2881), "range_2x": dict(m=1441, klo=30.0, khi=6.0),
               "golden_160": dict(iters=160)}


def c1_points():
    rng = np.random.default_rng(np.random.SeedSequence([SEED, 1]))
    out = []
    for _ in range(30):
        n = int(rng.choice((20, 40, 100, 200, 1000)))
        r = log_uniform(rng, 1e-3, 50.0)
        out.append((r, log_uniform(rng, 1e-3, table.muT_max(n)) / n, n))
    return out


def unit_C1():
    worst = {v: 0.0 for v in C1_VARIANTS}
    cases = [("goldman", ms) for ms in GS_MS] + [("random", p) for p in c1_points()]
    for kind, x in cases:
        if kind == "goldman":
            base = core.solve(dt=x / 1000, **GS).lc
        else:
            base = core.solve_groups(*x).lc
        for v, kw in C1_VARIANTS.items():
            alt = (core.solve(dt=x / 1000, **GS, **kw) if kind == "goldman" else core.solve_groups(*x, **kw)).lc
            worst[v] = max(worst[v], max(abs(alt[c] - base[c]) for c in COUNTINGS))
    return {"cases": len(cases), "worst_change": worst, "pass": all(w <= 1e-12 for w in worst.values())}


def unit_C2():
    mp.mp.dps = 40
    rows = []
    for ms in GS_MS:
        dt = ms / 1000
        sol = core.solve(dt=dt, **GS)
        s = mp.mpf(GS["sigma"]) * mp.sqrt(mp.mpf(dt))
        d = mp.mpf(GS["delta"])
        p = mp.mpf(GS["mu"]) * mp.mpf(dt)
        for c in COUNTINGS:
            h = mp.mpf(0)
            for u in sol.premia[c][::-1]:
                u = mp.mpf(float(u))
                a, b = u / s, (u - d) / s
                h = p * (u * (mp.ncdf(a) - mp.ncdf(b)) + s * (mp.npdf(a) - mp.npdf(b))) + h * ((1 - p) * mp.ncdf(a) + p * mp.ncdf(b))
            rows.append({"ms": ms, "counting": c, "gap_over_delta": float(abs(h - sol.h0[c]) / d)})
    worst = max(r["gap_over_delta"] for r in rows)
    return {"rows": rows, "worst": worst, "pass": worst <= 1e-12}


# ---- D ----

def d1_points():
    pts = []
    for ms, c in ((1, "section3"), (100, "section3"), (500, "section3"), (500, "figure6")):
        pts.append({"name": f"goldman {ms} ms", "dt": ms / 1000, "counting": c, **{k: GS[k] for k in ("sigma", "delta", "mu", "T")}})
    for r, p, n, c in ((1.0, 0.05, 20, "section3"), (0.05, 0.4, 40, "section3"), (0.2, 0.001, 1000, "section3"),
                       (0.2, 0.001, 1000, "figure6")):
        pts.append({"name": f"r {r}, mu dt {p}, n {n}", "dt": 1.0, "counting": c, "sigma": r, "delta": 1.0, "mu": p,
                    "T": float(n)})
    return pts


def _d_batch(kind, k, b, ka, kb, pts):
    pt = pts[k]
    sol = core.solve(pt["sigma"], pt["delta"], pt["mu"], pt["dt"], pt["T"])
    # seeds stay non negative: kind 1 or 4, the point, and k coded as 10 + 10k
    a1, a2 = sim.simulate_batch([SEED, kind, k, int(round(10 + 10 * kb))], b, BATCH, sol.premia[pt["counting"]], pt["dt"],
                                pt["delta"], pt["mu"], pt["sigma"], ka, kb)
    return {"acc": a1.tolist(), "acc2": a2.tolist()}


def d4_points():
    pts = d1_points()
    return [pts[2], pts[4]]


def _d_summary(prefix, pts, ks, units):
    out = []
    for k, pt in enumerate(pts):
        for kb in ks:
            acc = np.zeros(5)
            acc2 = np.zeros(5)
            for b in range(PATHS // BATCH):
                u = units[f"{prefix}_{k}_{kb:+g}_{b:02d}"]
                acc += u["acc"]
                acc2 += u["acc2"]
            sol = core.solve(pt["sigma"], pt["delta"], pt["mu"], pt["dt"], pt["T"])
            s = sim.summarize(acc, acc2, PATHS, sol.hbar)
            out.append({"point": pt["name"], "counting": pt["counting"], "k": kb, "dp": sol.lc[pt["counting"]], **s})
    return out


def report_D1(units):
    rows = _d_summary("D1", d1_points(), (0.0,), units)
    ok = True
    zs = []
    for r in rows:
        for key in ("a_plain", "a_cv"):
            z = (r[key][0] - r["dp"]) / r[key][1]
            r[f"z_{key[2:]}"] = z
            ok &= abs(z) <= 3
        zs.append(r["z_cv"])
    p = float(1 - stats.chi2.cdf(sum(z * z for z in zs), len(zs)))
    return {"rows": rows, "max_abs_z": max(max(abs(r["z_plain"]), abs(r["z_cv"])) for r in rows), "chi2_p_cv": p,
            "pass": bool(ok and p >= 0.01)}


def report_D4(units):
    rows = _d_summary("D4", d4_points(), (-0.5, 0.5), units)
    ok = True
    for r in rows:
        gain, se = r["b_minus_a"]
        r["gain_over_se"] = gain / se
        ok &= gain <= 3 * se
    return {"rows": rows, "pass": bool(ok)}


@njit(cache=True)
def _dense_max(h1, s, delta, p, lo, hi, m):
    best = -1e300
    for k in range(m):
        v = _rhs(lo + k * (hi - lo) / (m - 1), h1, s, delta, p)
        if v > best:
            best = v
    return best


def d2_points():
    rng = np.random.default_rng(np.random.SeedSequence([SEED, 2]))
    out = []
    for _ in range(200):
        n = int(rng.choice((20, 40, 100, 200)))
        out.append((log_uniform(rng, 1e-3, 50.0), log_uniform(rng, 1e-3, n / 2) / n, n))
    return out


def _d2_check(h, s, delta, p, slots):
    worst = -np.inf
    for i in slots:
        h1 = h[i + 1]
        dense = _dense_max(h1, s, delta, p, delta - 40 * s, delta + 10 * s, 20001)
        worst = max(worst, dense - h[i], 0.0 - h[i], h1 - h[i])
    return worst


def unit_D2(part):
    pts = d2_points()[part * 50:(part + 1) * 50]
    worst = -np.inf
    for r, p, n in pts:
        h, u = core.dp(n + 1, 1.0, 1.0, p, r)
        worst = max(worst, _d2_check(h, r, 1.0, p, range(len(u))))
    if part == 0:
        dt = 1e-3
        n = round(GS["T"] / dt)
        h, u = core.dp(n, dt, GS["delta"], GS["mu"], GS["sigma"])
        g = _d2_check(h, GS["sigma"] * math.sqrt(dt), GS["delta"], GS["mu"] * dt, range(0, len(u), 100))
        worst = max(worst, g / GS["delta"])
    return {"points": len(pts), "worst_gain_over_delta": float(worst), "pass": bool(worst <= 1e-12)}


def unit_D3():
    rng = np.random.default_rng(np.random.SeedSequence([SEED, 3]))
    cases = [dict(GS, dt=ms / 1000) for ms in GS_MS]
    for _ in range(50):
        n = int(rng.choice((20, 40, 100, 200, 1000)))
        r = log_uniform(rng, 1e-3, 50.0)
        p = log_uniform(rng, 1e-3, table.muT_max(n)) / n
        cases.append(dict(sigma=r, delta=1.0, mu=p, dt=1.0, T=float(n)))
    worst = -np.inf
    for cs in cases:
        sol = core.solve(**cs)
        s = cs["sigma"] * math.sqrt(cs["dt"])
        for c in COUNTINGS:
            u = sol.premia[c]
            h0 = sol.h0[c]
            trials = [u + e * s for e in (-2, -0.5, -0.1, -0.01, 0.01, 0.1, 0.5, 2)]
            for i in np.unique(np.linspace(0, len(u) - 1, 5).astype(int)):
                for e in (-0.1, 0.1):
                    v = u.copy()
                    v[i] += e * s
                    trials.append(v)
            for v in trials:
                gain = core.policy_value(v, cs["dt"], cs["delta"], cs["mu"], cs["sigma"]) - h0
                worst = max(worst, gain / cs["delta"])
    return {"cases": len(cases), "worst_gain_over_delta": float(worst), "pass": bool(worst <= 1e-12)}


# ---- E ----

def unit_E1():
    base = dict(GS, dt=0.1)
    bad = [("sigma", dict(sigma=-1.0)), ("sigma", dict(sigma=0.0)), ("delta", dict(delta=0.0)),
           ("delta", dict(delta=-0.1)), ("mu", dict(mu=0.0)), ("mu", dict(mu=-1.0)), ("dt", dict(dt=0.0)),
           ("dt", dict(dt=-0.001)), ("dt", dict(dt=11.0)), ("T/dt", dict(dt=0.003)), ("mu*dt", dict(mu=3.0, dt=0.5)),
           ("sigma", dict(sigma=float("nan"))), ("delta", dict(delta=float("inf"))), ("mu", dict(mu=float("nan"))),
           ("dt", dict(dt=float("nan"))), ("T", dict(T=float("inf"))), ("sigma", dict(sigma="0.01")),
           ("counting", dict(counting="figure7"))]
    rows = []
    for name, change in bad:
        args = dict(base, **change)
        try:
            core.lc(**args)
            rows.append({"case": repr(change), "raised": False})
        except ValueError as e:
            rows.append({"case": repr(change), "raised": True, "names_input": name in str(e), "message": str(e)})
    return {"rows": rows, "pass": all(r["raised"] and r["names_input"] for r in rows)}


def unit_E2():
    a = core.solve(dt=0.1, **GS)
    b = core.solve(dt=0.1, **GS)
    pt = d1_points()[2]
    sol = core.solve(pt["sigma"], pt["delta"], pt["mu"], pt["dt"], pt["T"])
    runs = [sim.simulate([SEED, 99], BATCH, sol.premia["section3"], pt["dt"], pt["delta"], pt["mu"], pt["sigma"],
                         sol.hbar) for _ in range(2)]
    same = a.lc == b.lc and np.array_equal(a.premia["section3"], b.premia["section3"]) and runs[0] == runs[1]
    return {"same_twice": bool(same), "pass": bool(same)}


def unit_E3():
    edge = 1 / math.sqrt(2 * math.pi)
    ok = (math.isnan(core.closed_form_lc(edge)) and math.isnan(core.closed_form_slope(edge))
          and math.isnan(core.closed_form_lc(1.0)) and math.isnan(core.closed_form_slope(1.0))
          and math.isfinite(core.closed_form_lc(edge * (1 - 1e-9))) and math.isfinite(core.closed_form_slope(0.3)))
    return {"pass": bool(ok)}


def unit_E4():
    v = core.lc(sigma=GS["sigma"], delta=GS["delta"], mu=0.05, dt=10.0, T=10.0)
    return {"lc": v, "pass": v == 1.0}


# ---- F ----

def f1_points(tab_meta):
    rng = np.random.default_rng(2)
    pts = []

    def node(n):
        x, y = table.grid(n)
        return x, y

    corners = [(n, i, j) for n in NS for i in (0, -1) for j in (0, -1)]
    for k in range(400):
        n = int(rng.choice(NS))
        c = str(rng.choice(COUNTINGS))
        x, y = node(n)
        dx, dy = x[1] - x[0], y[1] - y[0]
        if k < 100:
            a, b = x[rng.integers(len(x))], y[rng.integers(len(y))]
            kind = "node"
        elif k < 200:
            i, j = rng.integers(len(x) - 1), rng.integers(len(y) - 1)
            a, b = x[i] + dx / 2, y[j] + dy / 2
            kind = "midpoint"
        elif k < 300:
            a, b = rng.uniform(x[0], x[-1]), rng.uniform(y[0], y[-1])
            kind = "uniform"
        else:
            kind = "edge"
            if k - 300 < len(corners):
                n, i, j = corners[k - 300]
                x, y = node(n)
                a, b = x[i], y[j]
            else:
                side = rng.integers(4)
                t = rng.uniform(0, 1)
                d = rng.uniform(0, 1)
                if side == 0:
                    a, b = x[0] + d * dx, y[0] + t * (y[-1] - y[0])
                elif side == 1:
                    a, b = x[-1] - d * dx, y[0] + t * (y[-1] - y[0])
                elif side == 2:
                    a, b = x[0] + t * (x[-1] - x[0]), y[0] + d * dy
                else:
                    a, b = x[0] + t * (x[-1] - x[0]), y[-1] - d * dy
        pts.append({"kind": kind, "n": n, "counting": c, "r": float(math.exp(a)), "mu_dt": float(math.exp(b)) / n})
    return pts


def unit_F1(part):
    tab = table.Table(TABLE)
    pts = f1_points(tab.meta)[part * 100:(part + 1) * 100]
    rows = []
    for pt in pts:
        d = core.solve_groups(pt["r"], pt["mu_dt"], pt["n"]).lc[pt["counting"]]
        rows.append(dict(pt, direct=d))
    return {"rows": rows}


def report_F(units):
    rows = [r for part in range(4) for r in units[f"F1_{part}"]["rows"]]
    out = {}
    for step in (4, 2, 1):
        tab = table.Table(TABLE, step=step)
        worst, worst_kind = 0.0, {}
        for r in rows:
            t = float(tab.lc_groups(r["r"], r["mu_dt"], r["n"], r["counting"])[0])
            e = abs(t - r["direct"]) / max(1e-3 * abs(r["direct"]), 1e-5)
            if step == 1:
                r["table"] = t
                r["err_over_allowed"] = e
            worst = max(worst, e)
            worst_kind[r["kind"]] = max(worst_kind.get(r["kind"], 0.0), e)
        out[step] = {"worst_err_over_allowed": worst, "by_kind": worst_kind}
    f1 = {"points": len(rows), "worst_err_over_allowed": out[1]["worst_err_over_allowed"],
          "worst_abs_err": max(abs(r["table"] - r["direct"]) for r in rows),
          "by_kind": out[1]["by_kind"], "pass": out[1]["worst_err_over_allowed"] <= 1.0}
    f4 = {"worst_err_over_allowed_by_step": {str(k): v["worst_err_over_allowed"] for k, v in out.items()},
          "pass": out[4]["worst_err_over_allowed"] > out[2]["worst_err_over_allowed"] > out[1]["worst_err_over_allowed"]}
    return f1, f4


def unit_F2():
    tab = table.Table(TABLE)
    n = 1000
    lo_r, hi_r = 1e-3, 50.0
    lo_m, hi_m = 1e-3, table.muT_max(n)
    refused = []
    for name, call in (("r low", lambda: tab.lc_groups(lo_r * 0.999, 0.001, n)),
                       ("r high", lambda: tab.lc_groups(hi_r * 1.001, 0.001, n)),
                       ("muT low", lambda: tab.lc_groups(0.1, lo_m * 0.999 / n, n)),
                       ("muT high", lambda: tab.lc_groups(0.1, hi_m * 1.001 / n, n)),
                       ("n not tabled", lambda: tab.lc(GS["sigma"], GS["delta"], GS["mu"], 0.002, 10.0)),
                       ("T not whole slots", lambda: tab.lc(GS["sigma"], GS["delta"], GS["mu"], 0.001, 10.0005)),
                       ("counting", lambda: tab.lc_groups(0.1, 0.001, n, "figure7"))):
        try:
            call()
            refused.append({"case": name, "raised": False})
        except ValueError:
            refused.append({"case": name, "raised": True})
    answered = []
    for name, (r, m) in (("corner low", (lo_r, lo_m)), ("corner high", (hi_r, hi_m)), ("r edge", (lo_r, 1.0))):
        try:
            v = float(tab.lc_groups(r, m / n, n)[0])
            answered.append({"case": name, "answered": True, "lc": v})
        except ValueError:
            answered.append({"case": name, "answered": False})
    # same n at another horizon is the same problem in other units
    other_T = float(tab.lc(GS["sigma"] / math.sqrt(2), GS["delta"], GS["mu"] / 2, 0.002, 20.0)[0])
    same_n = float(tab.lc(GS["sigma"], GS["delta"], GS["mu"], 0.001, 10.0)[0])
    return {"refused": refused, "answered": answered, "other_T_same_n": [other_T, same_n],
            "pass": all(r["raised"] for r in refused) and all(a["answered"] for a in answered)}


def unit_F3():
    tmp = Path(tempfile.mkdtemp())
    shutil.copy(TABLE.with_suffix(".npz"), tmp / "t.npz")
    meta = json.loads(TABLE.with_suffix(".json").read_text())
    meta["core_sha256"] = "0" * 64
    (tmp / "t.json").write_text(json.dumps(meta))
    try:
        table.Table(tmp / "t")
        raised = False
    except ValueError:
        raised = True
    shutil.rmtree(tmp)
    return {"stale_table_refused": raised, "pass": raised}


# ---- G ----

def unit_G():
    tab = table.Table(TABLE)
    rng = np.random.default_rng(np.random.SeedSequence([SEED, 7]))
    cells = []
    for _ in range(60):
        r100 = log_uniform(rng, 1e-2, 10.0)
        muT = log_uniform(rng, 1e-2, 9.0)
        cells.append(dict(sigma=r100 / math.sqrt(0.1), delta=1.0, mu=muT / 10.0))
    dts = [ms / 1000 for ms in GS_MS]
    core.solve(dt=0.5, **GS)
    t0 = time.perf_counter()
    for _ in range(5):
        for dt in dts:
            core.solve(dt=dt, **GS)
    per_cell_direct = (time.perf_counter() - t0) / 5
    t0 = time.perf_counter()
    for c in cells:
        for dt in dts:
            core.solve(dt=dt, T=10.0, **c)
    one_day_direct = time.perf_counter() - t0
    sig = np.array([c["sigma"] for c in cells * 15])
    dl = np.array([c["delta"] for c in cells * 15])
    mu = np.array([c["mu"] for c in cells * 15])
    t0 = time.perf_counter()
    for dt in dts:
        for cnt in COUNTINGS:
            tab.lc(sig, dl, mu, dt, 10.0, cnt)
    sweep_table = time.perf_counter() - t0
    t0 = time.perf_counter()
    for dt in dts:
        for cnt in COUNTINGS:
            tab.lc(GS["sigma"], GS["delta"], GS["mu"], dt, 10.0, cnt)
    per_cell_table = time.perf_counter() - t0
    # the table was built in pieces, so its build time is estimated from timed nodes
    node_s = {}
    for n in NS:
        x, y = table.grid(n)
        t0 = time.perf_counter()
        for i, j in ((0, 0), (len(x) // 2, len(y) // 2), (-1, -1), (len(x) // 4, -1), (-1, 0)):
            table._node((x[i], y[j], n))
        node_s[n] = (time.perf_counter() - t0) / 5
    build_cpu = sum(v * table.NX * table.NY for v in node_s.values())
    return {"per_cell_direct_s": per_cell_direct, "per_cell_table_s": per_cell_table,
            "sweep_direct_one_day_60_symbols_s": one_day_direct,
            "sweep_direct_60x15x6_s_extrapolated": one_day_direct * 15,
            "sweep_table_60x15x6_both_countings_s": sweep_table,
            "table_node_s_by_n": {str(k): v for k, v in node_s.items()}, "table_build_cpu_s_estimate": build_cpu,
            "cores": 2, "note": "direct sweep timed on one day of 60 symbols and multiplied by 15"}


# ---- running ----

def unit_list():
    names = ["A1", "A2", "A3", "B1", "B2"] + [f"B3_{n}" for n in NS] + ["B4", "B5", "B6", "B7", "B8", "C1", "C2"]
    names += [f"D1_{k}_+0_{b:02d}" for k in range(len(d1_points())) for b in range(PATHS // BATCH)]
    names += [f"D2_{p}" for p in range(4)] + ["D3"]
    names += [f"D4_{k}_{kb:+g}_{b:02d}" for k in range(2) for kb in (-0.5, 0.5) for b in range(PATHS // BATCH)]
    names += ["E1", "E2", "E3", "E4"] + [f"F1_{p}" for p in range(4)] + ["F2", "F3", "G"]
    return names


def run_unit(name):
    if name.startswith("B3_"):
        return unit_B3(int(name[3:]))
    if name.startswith("D1_") or name.startswith("D4_"):
        kind, k, kb, b = name.split("_")
        pts = d1_points() if kind == "D1" else d4_points()
        return _d_batch(int(kind[1]), int(k), int(b), 0.0, float(kb), pts)
    if name.startswith("D2_"):
        return unit_D2(int(name[3:]))
    if name.startswith("F1_"):
        return unit_F1(int(name[3:]))
    return globals()[f"unit_{name}"]()


def cmd_units(budget, only):
    UNITS.mkdir(parents=True, exist_ok=True)
    c = commit()
    t0 = time.time()
    for name in unit_list():
        if only and not name.startswith(only):
            continue
        f = UNITS / f"{name}.json"
        if f.exists():
            continue
        if time.time() - t0 > budget:
            print("budget used, stopping")
            return
        if name[0] in "FG" and not TABLE.with_suffix(".json").exists():
            print(f"{name} waits for the table")
            continue
        t1 = time.time()
        out = run_unit(name)
        f.write_text(json.dumps({"commit": c, "seconds": round(time.time() - t1, 2), "out": out}, default=plain))
        print(f"{name}: {time.time() - t1:.1f} s" + ("" if "pass" not in out else f", pass {out['pass']}"))


def cmd_table(budget, worker, workers):
    left, sec = table.build_rows(ROWS, NS, budget=budget, worker=worker, workers=workers)
    f = ROWS / f"seconds_w{worker}.txt"
    f.write_text(str(float(f.read_text()) + sec if f.exists() else sec))
    print(f"{left} rows left")
    if left == 0:
        table.assemble(ROWS, TABLE, NS, meta_extra={"provenance": {"code_commit": commit(), "inputs": []}})
        print("wrote", TABLE.with_suffix(".npz").relative_to(HERE))


def cmd_report():
    names = unit_list()
    missing = [n for n in names if not (UNITS / f"{n}.json").exists()]
    if missing:
        raise SystemExit(f"{len(missing)} units not run yet, first {missing[0]}")
    raw = {n: json.loads((UNITS / f"{n}.json").read_text()) for n in names}
    commits = {v["commit"] for v in raw.values()}
    if len(commits) != 1 or any(c.endswith("+changes") for c in commits):
        raise SystemExit(f"units come from more than one commit or uncommitted code: {sorted(commits)}")
    u = {n: v["out"] for n, v in raw.items()}
    checks = {k: u[k] for k in ("A1", "A2", "A3", "B1", "B2", "B4", "B5", "B6", "B7", "B8", "C1", "C2", "D3",
                                "E1", "E2", "E3", "E4", "F2", "F3")}
    checks["B3"] = {"by_n": [u[f"B3_{n}"] for n in NS], "pass": all(u[f"B3_{n}"]["pass"] for n in NS)}
    d2 = [u[f"D2_{p}"] for p in range(4)]
    checks["D2"] = {"points": sum(d["points"] for d in d2), "worst_gain_over_delta": max(d["worst_gain_over_delta"] for d in d2),
                    "pass": all(d["pass"] for d in d2)}
    checks["D1"] = report_D1(u)
    checks["D4"] = report_D4(u)
    checks["F1"], checks["F4"] = report_F(u)
    budget = {"search_C1": max(checks["C1"]["worst_change"].values()), "rounding_C2": checks["C2"]["worst"],
              "cache_F1_abs": checks["F1"]["worst_abs_err"]}
    out = {"checks": dict(sorted(checks.items())), "error_budget": budget,
           "failed": sorted(k for k, v in checks.items() if not v["pass"]),
           "all_pass": all(v["pass"] for v in checks.values()),
           "provenance": {"code_commit": commits.pop(), "inputs": []}}
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / "checks.json").write_text(json.dumps(out, indent=1, default=plain) + "\n")
    perf = dict(u["G"], unit_seconds={n: raw[n]["seconds"] for n in names},
                provenance=out["provenance"])
    (RESULTS / "perf.json").write_text(json.dumps(perf, indent=1, default=plain) + "\n")
    print("failed:", out["failed"] or "none")
    return 0 if out["all_pass"] else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["table", "units", "report"])
    ap.add_argument("--budget", type=float, default=float("inf"))
    ap.add_argument("--only", default="")
    ap.add_argument("--worker", type=int, default=0)
    ap.add_argument("--workers", type=int, default=1)
    a = ap.parse_args()
    if a.what == "table":
        cmd_table(a.budget, a.worker, a.workers)
    elif a.what == "units":
        cmd_units(a.budget, a.only)
    else:
        sys.exit(cmd_report())


if __name__ == "__main__":
    main()
