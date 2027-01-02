"""Exploratory look at the negative keep LC at 1 ms on the build days, with its rule and stop point in the replay
README under "Exploratory look at negative LC at 1 ms, written 2027-01-01 before the run". Run once.

It reads only what is on disk, the results files in results/replay_v2 and the per episode values in
data/replay_values_v2, after checking every values file against the SHA256 in its results file. It changes no
engine code, no rule, no setting and the kept set, and it reruns nothing. Descriptive counts, medians and
quartiles only.

Scope. The 75 days kept in replay_v2 (V(0) above V(cross) under front), front queue, walk the book, trades only
fills, rule (i) keep with rule (ii) reset beside it, at 1 ms with 10 ms beside.

    (i)   fills at own price and fills from above, delayed trader under keep and reset and the zero latency trader,
          per kept day
    (ii)  V(0) - V(delay) in ticks per day, over the episodes LC uses, and its sign by day
    (iii) whether the days with a negative 1 ms keep gap sit in the 6 kept days flagged zero tick at 1 ms, in one
          build date, or in the days with few zero latency fills (at or below the kept day median)
    (iv)  on those days, own price fills against zero latency, fills from above against zero latency, and the mean
          floored 1 ms premium in ticks against delta in ticks

    python explore_neg_lc_v2.py --dir results/replay_v2 --values data/replay_values_v2 --out results/explore_neg_lc_v2
"""

import argparse
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DELAYS = ("1", "10")
RULES = {"keep": "", "reset": "/reset"}
OWN, ABOVE = 1, 2  # columns of counts.by_setting


def floor_ticks(u, tick):
    return np.floor(u / tick + 1e-9)


def q(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    if not x.size:
        return None
    return {"n": int(x.size), "q1": float(np.percentile(x, 25)), "median": float(np.median(x)),
            "q3": float(np.percentile(x, 75)), "total": float(x.sum())}


def sign_counts(x):
    x = np.asarray(x, float)
    return {"negative": int((x < 0).sum()), "zero": int((x == 0).sum()), "positive": int((x > 0).sum())}


def share(mask, sub):
    n = int(sub.sum())
    k = int((mask & sub).sum())
    return {"days": n, "with": k, "share": k / n if n else None}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dir", required=True)
    p.add_argument("--values", required=True)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    out = Path(a.out)
    if out.exists():
        sys.exit(f"{out} exists; not writing over it")
    top = HERE.parent.parent
    dirty = subprocess.run(["git", "-C", str(top), "status", "--porcelain", "--", str(HERE)],
                           capture_output=True, text=True).stdout.strip()
    if dirty:
        sys.exit("uncommitted changes in replay/; commit first")
    commit = subprocess.run(["git", "-C", str(top), "rev-parse", "--short", "HEAD"],
                            capture_output=True, text=True).stdout.strip()
    c0 = time.process_time()

    days, read, vread = [], [], []
    for f in sorted(Path(a.dir).glob("2026-*.json")):
        d = json.loads(f.read_text())
        if d["rules"]["settings"] != "v2":
            sys.exit(f"{f.name} wasn't run with --v2")
        vf = Path(a.values) / d["provenance"]["values_file"]["file"]
        h = hashlib.sha256(vf.read_bytes()).hexdigest()
        if h != d["provenance"]["values_file"]["sha256"]:
            sys.exit(f"{vf.name} doesn't match the SHA256 in {f.name}")
        z = np.load(vf)
        keys = [str(k) for k in z["keys"]]
        tick = float(d["inputs"]["tick"])
        dticks = int(d["inputs"]["delta_ticks"])
        cnt = d["counts"]["by_setting"]
        v0, vc = z["values"][keys.index("zero/front")], z["values"][keys.index("cross")]
        kept = bool(d["means"]["zero/front"]["mean"] - d["means"]["cross"]["mean"] > 0)
        row = {"day": d["day"], "symbol": d["symbol"], "kept": kept, "tick": tick, "delta_ticks": dticks,
               "zero": {"own": cnt["zero/front"][OWN], "above": cnt["zero/front"][ABOVE]}, "by_delay": {}}
        for dl in DELAYS:
            u = np.asarray(z[f"premia_{dl}ms"], float)
            fin = np.isfinite(u)
            ft = floor_ticks(u[fin], tick)
            r = {"zero_tick_any": bool((ft == 0).any()),
                 "premium_ticks_mean_minus_delta": float(ft.mean() - dticks) if fin.any() else None}
            for nm, sfx in RULES.items():
                k = f"{dl}ms/front/walk/section3{sfx}"
                vd = z["values"][keys.index(k)]
                ok = np.isfinite(v0) & np.isfinite(vd) & np.isfinite(vc)
                g = float((v0[ok].mean() - vd[ok].mean()) / tick) if ok.any() else None
                s = d["lc"][k]["lc"]
                r[nm] = {"own": cnt[k][OWN], "above": cnt[k][ABOVE], "gap_ticks": g, "lc": s,
                         "v0_minus_vcross_ticks": float((v0[ok].mean() - vc[ok].mean()) / tick) if ok.any() else None}
            row["by_delay"][dl] = r
        days.append(row)
        read.append({"file": f.name, "sha256": hashlib.sha256(f.read_bytes()).hexdigest()})
        vread.append({"file": vf.name, "sha256": h, "kept": "outside git"})

    K = [r for r in days if r["kept"]]
    if len(K) != 75:
        sys.exit(f"{len(K)} kept days, expected 75")
    zt1 = np.array([r["by_delay"]["1"]["zero_tick_any"] for r in K])
    if int(sum(r["by_delay"]["1"]["zero_tick_any"] for r in days)) != 17 or int(zt1.sum()) != 6:
        sys.exit("zero tick flag at 1 ms doesn't give 17 days and 6 kept days")

    summ = {"label": "exploratory, run once, build days only", "kept_days": len(K), "symbol_days": len(days),
            "setting": "front queue, walk the book, trades only fills", "by_delay": {}}
    zero_own = np.array([r["zero"]["own"] for r in K], float)
    zero_above = np.array([r["zero"]["above"] for r in K], float)
    zero_fills = zero_own + zero_above
    few = zero_fills <= np.median(zero_fills)
    date = np.array([r["day"] for r in K])
    summ["zero_latency"] = {"own": q(zero_own), "above": q(zero_above), "fills_median": float(np.median(zero_fills))}

    for dl in DELAYS:
        R = {}
        for nm in RULES:
            own = np.array([r["by_delay"][dl][nm]["own"] for r in K], float)
            above = np.array([r["by_delay"][dl][nm]["above"] for r in K], float)
            g = np.array([np.nan if r["by_delay"][dl][nm]["gap_ticks"] is None else r["by_delay"][dl][nm]["gap_ticks"]
                          for r in K])
            lcv = np.array([np.nan if r["by_delay"][dl][nm]["lc"] is None else r["by_delay"][dl][nm]["lc"] for r in K])
            R[nm] = {"own": q(own), "above": q(above), "gap_ticks": q(g), "gap_sign": sign_counts(g[np.isfinite(g)]),
                     "lc_sign": sign_counts(lcv[np.isfinite(lcv)]),
                     "gap_sign_matches_lc_sign": int((np.sign(g) == np.sign(lcv))[np.isfinite(g) & np.isfinite(lcv)].sum())}
            if nm != "keep":
                continue
            neg, rest = g < 0, ~(g < 0)
            zt = np.array([r["by_delay"][dl]["zero_tick_any"] for r in K])
            dn_own, dn_above = own - zero_own, above - zero_above
            prem = np.array([np.nan if r["by_delay"][dl]["premium_ticks_mean_minus_delta"] is None
                             else r["by_delay"][dl]["premium_ticks_mean_minus_delta"] for r in K])
            feats = {"zero_tick_flagged": zt, "date_2026_10_01": date == "2026-10-01",
                     "date_2026_11_01": date == "2026-11-01", "few_zero_latency_fills": few,
                     "own_more_than_zero": dn_own > 0, "above_fewer_than_zero": dn_above < 0,
                     "premium_above_delta": prem > 0}
            R[nm]["where_negative"] = {f: {"negative_days": share(m, neg), "other_kept_days": share(m, rest)}
                                       for f, m in feats.items()}
            R[nm]["negative_days_fill_gaps"] = {"own_minus_zero": q(dn_own[neg]), "above_minus_zero": q(dn_above[neg]),
                                                "premium_ticks_minus_delta": q(prem[neg]),
                                                "own_and_above_both": int((neg & (dn_own > 0) & (dn_above < 0)).sum()),
                                                "neither": int((neg & ~(dn_own > 0) & ~(dn_above < 0)).sum())}
            R[nm]["other_days_fill_gaps"] = {"own_minus_zero": q(dn_own[rest]), "above_minus_zero": q(dn_above[rest]),
                                             "premium_ticks_minus_delta": q(prem[rest])}
            # the criterion written before the run: at least two thirds of the negative days carry the feature and
            # its share there is at least 20 points above its share on the other kept days
            R[nm]["accounts_for_sign"] = [f for f, m in feats.items()
                                          if share(m, neg)["share"] is not None and share(m, rest)["share"] is not None
                                          and share(m, neg)["share"] >= 2 / 3
                                          and share(m, neg)["share"] - share(m, rest)["share"] >= 0.20]
        summ["by_delay"][dl] = R
    summ["cpu_s"] = time.process_time() - c0
    summ["provenance"] = {"code_commit": commit, "inputs": [], "results_read": read, "values_read": vread}
    out.mkdir(parents=True)
    (out / "per_day.json").write_text(json.dumps({"provenance": summ["provenance"], "days": days}, indent=1))
    (out / "summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps({k: summ[k] for k in ("kept_days", "zero_latency", "by_delay")}, indent=1))


if __name__ == "__main__":
    main()
