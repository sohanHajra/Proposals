"""Block bootstrap on the replay on the 10 s episode grid (results/replay_v3), the same code as
bootstrap_block_v2.py with the block lengths in episodes for the 10 s grid, with its rule in the replay README
under "Replay on the 10 s episode grid, written 2027-01-01 before the run". The 1 h blocks are the noise floor's
method from 2027-01-01 and the 10 min blocks are reported beside them. Run once.

Within each symbol day the 8,640 episode slots are cut into non overlapping blocks of consecutive slots, 60 slots
(10 min) or 360 slots (1 h), and the day is rebuilt by drawing that many blocks with replacement, the same draw
for every setting. The day's LC is computed as in bootstrap_v2.py and real_day.measure. Front queue, walk the book,
trades only fills, rule (i) keep with rule (ii) reset beside it, at all six delays. 500 draws per block length,
seed 20261128, one numpy generator, block length 60 first and then 360, draws in order, days in file name order.

It reads the single episode SEs from results/bootstrap_v3/per_day.json and reports, per block length:
    (i)   per delay, the median and quartiles across the kept days of block SE over single episode SE
    (ii)  the noise floor counts, model LC under twice the block SE, over the kept days and over all days
    (iii) the 95% interval on the median LC over the kept days at every delay, keep and reset
The kept set stays the days kept in the full sample, as in bootstrap_v3.

    python bootstrap_block_v3.py --dir results/replay_v3 --values data/replay_values_v3 \
        --single results/bootstrap_v3/per_day.json --out results/bootstrap_block_v3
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
DELAYS = ("1", "10", "50", "100", "250", "500")
RULES = {"keep": "", "reset": "/reset"}
BLOCKS = (60, 360)
DRAWS, SEED = 500, 20261128


def lc(a, b, c):
    ok = np.isfinite(a) & np.isfinite(b) & np.isfinite(c)
    if not ok.any():
        return np.nan
    am = a[ok].mean()
    num, den = am - b[ok].mean(), am - c[ok].mean()
    return num / den if den != 0 else np.nan


def qs(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    return {"n": int(x.size), "q1": float(np.percentile(x, 25)), "median": float(np.median(x)),
            "q3": float(np.percentile(x, 75))}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dir", required=True)
    p.add_argument("--values", required=True)
    p.add_argument("--single", required=True)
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
    c0, w0 = time.process_time(), time.time()

    sp = Path(a.single)
    single = {(r["day"], r["symbol"]): r for r in json.loads(sp.read_text())["days"]}
    files = sorted(Path(a.dir).glob("2026-*.json"))
    names = ["cross", "zero/front"] + [f"{dl}ms/front/walk/section3{s}" for s in RULES.values() for dl in DELAYS]
    days, rows, read, vread = [], [], [], []
    for f in files:
        d = json.loads(f.read_text())
        if d["rules"]["settings"] != "v2" or d["spacing_s"] != 10 or "episode_grid" not in d["rules"]:
            sys.exit(f"{f.name} wasn't run with --v2 --grid10")
        vf = Path(a.values) / d["provenance"]["values_file"]["file"]
        h = hashlib.sha256(vf.read_bytes()).hexdigest()
        if h != d["provenance"]["values_file"]["sha256"]:
            sys.exit(f"{vf.name} doesn't match the SHA256 in {f.name}")
        z = np.load(vf)
        keys = [str(k) for k in z["keys"]]
        v = z["values"][[keys.index(n) for n in names]]
        if v.shape[1] % max(BLOCKS):
            sys.exit(f"{f.name}: {v.shape[1]} slots don't split into whole blocks")
        for i, n in enumerate(names[2:], 2):
            x, s = lc(v[1], v[i], v[0]), d["lc"][n]["lc"]
            if not ((s is None and np.isnan(x)) or x == s):
                sys.exit(f"{f.name} {n}: {x} recomputed, {s} stored")
        days.append(d)
        rows.append(v)
        read.append({"file": f.name, "sha256": hashlib.sha256(f.read_bytes()).hexdigest()})
        vread.append({"file": vf.name, "sha256": h, "kept": "outside git"})

    nd, nl = len(days), len(names) - 2
    full_lc = np.array([[lc(v[1], v[i], v[0]) for i in range(2, len(names))] for v in rows])
    kept = np.array([single[(d["day"], d["symbol"])]["v0_above_cross"] for d in days])
    summ_single = json.loads((sp.parent / "summary.json").read_text())
    if int(kept.sum()) != summ_single["kept_days"]:
        sys.exit(f"{int(kept.sum())} kept days, {summ_single['kept_days']} in the single episode summary")
    model = np.array([[d["model"][dl]["lc_section3"] for dl in DELAYS] for d in days])
    se1 = np.array([[single[(d["day"], d["symbol"])]["by_delay"][dl][nm]["se"] for nm in RULES for dl in DELAYS]
                    for d in days])

    for j, d in enumerate(days):
        for r, nm in enumerate(RULES):
            for k, dl in enumerate(DELAYS):
                s = single[(d["day"], d["symbol"])]["by_delay"][dl]
                if bool(model[j, k] < 2 * se1[j, r * len(DELAYS) + k]) != s[nm]["model_below_2se"] \
                        or model[j, k] != s["model_section3"]:
                    sys.exit(f"{d['day']} {d['symbol']} {dl} {nm}: single episode noise floor doesn't match")

    rng = np.random.default_rng(SEED)
    summ = {"label": "noise floor method from 2027-01-01 (1 h blocks, 10 min beside), run once, build days only", "draws": DRAWS, "seed": SEED, "blocks": list(BLOCKS),
            "symbol_days": nd, "kept_days": int(kept.sum()),
            "setting": "front queue, walk the book, trades only fills",
            "resample": "non overlapping blocks of consecutive episode slots with replacement within each symbol "
                        "day, same draw for every setting, block length 60 first then 360 on one generator",
            "single_episode_noise_floor_kept": {}, "by_block": {}}
    per_day = [{"day": d["day"], "symbol": d["symbol"], "kept": bool(kept[j]), "by_block": {}} for j, d in enumerate(days)]
    for k, dl in enumerate(DELAYS):
        summ["single_episode_noise_floor_kept"][dl] = {nm: int((model[kept, k] < 2 * se1[kept, r * len(DELAYS) + k]).sum())
                                                       for r, nm in enumerate(RULES)}
    for L in BLOCKS:
        blc = np.empty((DRAWS, nd, nl))
        for b in range(DRAWS):
            for j, v in enumerate(rows):
                nb = v.shape[1] // L
                starts = rng.integers(0, nb, nb) * L
                idx = (starts[:, None] + np.arange(L)[None, :]).ravel()
                w = v[:, idx]
                for i in range(nl):
                    blc[b, j, i] = lc(w[1], w[2 + i], w[0])
        se = np.nanstd(blc, axis=0, ddof=1)
        ratio = se / se1
        S = {"by_delay": {}}
        for k, dl in enumerate(DELAYS):
            mm = float(np.median(model[kept, k]))
            row = {"model_median_kept": mm}
            for r, nm in enumerate(RULES):
                i = r * len(DELAYS) + k
                meds = np.array([np.median(x[np.isfinite(x)]) for x in blc[:, kept, i]])
                lo, hi = float(np.percentile(meds, 2.5)), float(np.percentile(meds, 97.5))
                row[nm] = {"median_kept": float(np.median(full_lc[kept, i][np.isfinite(full_lc[kept, i])])),
                           "lo_2_5": lo, "hi_97_5": hi, "contains_zero": bool(lo <= 0 <= hi),
                           "contains_model": bool(lo <= mm <= hi),
                           "se_ratio_kept": qs(ratio[kept, i]), "se_median_kept": float(np.median(se[kept, i])),
                           "model_below_2se_kept": int((model[kept, k] < 2 * se[kept, i]).sum()),
                           "model_below_2se_all": int((model[:, k] < 2 * se[:, i]).sum())}
            S["by_delay"][dl] = row
        summ["by_block"][str(L)] = S
        for j in range(nd):
            per_day[j]["by_block"][str(L)] = {dl: {nm: {"se": float(se[j, r * len(DELAYS) + k]),
                                                        "se_ratio": float(ratio[j, r * len(DELAYS) + k])}
                                                   for r, nm in enumerate(RULES)} for k, dl in enumerate(DELAYS)}
    summ["cpu_s"] = time.process_time() - c0
    summ["wall_s"] = time.time() - w0
    summ["provenance"] = {"code_commit": commit, "inputs": [],
                          "results_read": read + [{"file": str(sp), "sha256": hashlib.sha256(sp.read_bytes()).hexdigest()}],
                          "values_read": vread}
    out.mkdir(parents=True)
    (out / "per_day.json").write_text(json.dumps({"provenance": summ["provenance"], "days": per_day}, indent=1))
    (out / "summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps({k: summ[k] for k in ("single_episode_noise_floor_kept", "by_block", "cpu_s")}, indent=1))


if __name__ == "__main__":
    main()
