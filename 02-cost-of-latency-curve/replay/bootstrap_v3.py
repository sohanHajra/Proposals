"""The episode bootstrap on the replay on the 10 s episode grid (results/replay_v3), the same code as
bootstrap_v2.py with only the input check changed, with its rule in the replay README under "Replay on the 10 s
episode grid, written 2027-01-01 before the run".

For every symbol day the episodes are drawn with replacement, all of the day's episode slots, the same draw for
every setting, and the day's LC is computed again exactly as real_day.measure does, over the episodes where cross,
zero latency and the trader all have a value, (mean V(0) - mean V(delay)) / (mean V(0) - mean V(cross)). Front
queue, walk the book, trades only fills, rule (i) keep as the primary and rule (ii) reset beside it, at all six
delays. Whether a day has V(0) above V(cross) is read as in summarize_replay, from the means of each setting over
its own episodes.

Two outputs go in a new folder that must not exist yet. per_day.json has, for every symbol day and delay, the full
sample LC, the bootstrap SE (standard deviation over the draws), the model LC and whether the model LC is below
twice the SE, and how many draws flip V(0) > V(cross). summary.json has, for keep and reset at every delay, the
median LC over the days kept in the full sample (the kept set stays fixed in every draw), its 2.5 and 97.5
percentiles over the draws, whether 0 and the model median sit inside, and the noise floor counts, with the flip
counts beside them.

One process, draws in order, days in file name order inside each draw, one numpy generator.

    python bootstrap_v3.py --dir results/replay_v3 --values data/replay_values_v3 --out results/bootstrap_v3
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
DRAWS, SEED = 500, 20261128


def lc(a, b, c):
    """real_day.measure's LC for one setting, nan when no episode has all three values or the gap is 0."""
    ok = np.isfinite(a) & np.isfinite(b) & np.isfinite(c)
    if not ok.any():
        return np.nan
    am = a[ok].mean()
    num, den = am - b[ok].mean(), am - c[ok].mean()
    return num / den if den != 0 else np.nan


def gap(z, c):
    """V(0) under front minus V(cross), each the mean over its own episodes, as in summarize_replay."""
    return np.nanmean(z) - np.nanmean(c)


def pct(x, q):
    return float(np.percentile(x, q))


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
    c0, w0 = time.process_time(), time.time()

    files = sorted(Path(a.dir).glob("2026-*.json"))
    days, rows, read, vread = [], [], [], []
    names = ["cross", "zero/front"] + [f"{dl}ms/front/walk/section3{s}" for s in RULES.values() for dl in DELAYS]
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
        # the full sample must give the stored LCs exactly
        for i, n in enumerate(names[2:], 2):
            x, s = lc(v[1], v[i], v[0]), d["lc"][n]["lc"]
            if not ((s is None and np.isnan(x)) or x == s):
                sys.exit(f"{f.name} {n}: {x} recomputed, {s} stored")
        g = gap(v[1], v[0])
        if g != d["means"]["zero/front"]["mean"] - d["means"]["cross"]["mean"]:
            sys.exit(f"{f.name}: V(0) - V(cross) differs from the stored means")
        days.append(d)
        rows.append(v)
        read.append({"file": f.name, "sha256": hashlib.sha256(f.read_bytes()).hexdigest()})
        vread.append({"file": vf.name, "sha256": h, "kept": "outside git"})

    nd, nl = len(days), len(names) - 2
    full_lc = np.array([[lc(v[1], v[i], v[0]) for i in range(2, len(names))] for v in rows])
    full_gap = np.array([gap(v[1], v[0]) for v in rows])
    kept = full_gap > 0
    model = np.array([[d["model"][dl]["lc_section3"] for dl in DELAYS] for d in days])

    rng = np.random.default_rng(SEED)
    blc = np.empty((DRAWS, nd, nl))
    bgap = np.empty((DRAWS, nd))
    for b in range(DRAWS):
        for j, v in enumerate(rows):
            n = v.shape[1]
            w = v[:, rng.integers(0, n, n)]
            bgap[b, j] = gap(w[1], w[0])
            for i in range(nl):
                blc[b, j, i] = lc(w[1], w[2 + i], w[0])

    flips = (bgap > 0) != kept[None, :]
    se = np.nanstd(blc, axis=0, ddof=1)
    finite = np.isfinite(blc).sum(axis=0)

    per_day = []
    for j, d in enumerate(days):
        row = {"day": d["day"], "symbol": d["symbol"], "v0_above_cross": bool(kept[j]),
               "v0_minus_vcross": float(full_gap[j]), "draws_flipping_v0_above_cross": int(flips[:, j].sum()),
               "by_delay": {}}
        for k, dl in enumerate(DELAYS):
            row["by_delay"][dl] = {"model_section3": float(model[j, k])}
            for r, (nm, _) in enumerate(RULES.items()):
                i = r * len(DELAYS) + k
                row["by_delay"][dl][nm] = {"lc": None if np.isnan(full_lc[j, i]) else float(full_lc[j, i]),
                                           "se": float(se[j, i]), "draws_with_lc": int(finite[j, i]),
                                           "model_below_2se": bool(model[j, k] < 2 * se[j, i])}
        per_day.append(row)

    summ = {"draws": DRAWS, "seed": SEED, "symbol_days": nd, "kept_days": int(kept.sum()),
            "setting": "front queue, walk the book, trades only fills",
            "resample": "episodes with replacement within each symbol day, same draw for every setting",
            "flips": {"draws_with_any_kept_day_not_above": int(flips[:, kept].any(axis=1).sum()),
                      "draws_with_any_excluded_day_above": int(flips[:, ~kept].any(axis=1).sum()),
                      "kept_day_draw_flips": int(flips[:, kept].sum()),
                      "excluded_day_draw_flips": int(flips[:, ~kept].sum()),
                      "kept_days_that_ever_flip": int(flips[:, kept].any(axis=0).sum()),
                      "excluded_days_that_ever_flip": int(flips[:, ~kept].any(axis=0).sum()),
                      "kept_flips_per_draw_max": int(flips[:, kept].sum(axis=1).max())},
            "by_delay": {}}
    for k, dl in enumerate(DELAYS):
        mm = float(np.median(model[kept, k]))
        row = {"model_median_kept": mm}
        for r, nm in enumerate(RULES):
            i = r * len(DELAYS) + k
            fm = float(np.median(full_lc[kept, i][np.isfinite(full_lc[kept, i])]))
            meds = np.array([np.median(x[np.isfinite(x)]) for x in blc[:, kept, i]])
            lo, hi = pct(meds, 2.5), pct(meds, 97.5)
            case = "a" if lo <= 0 <= hi else ("b" if hi < 0 else "c")
            row[nm] = {"median_kept": fm, "lo_2_5": lo, "hi_97_5": hi, "draw_median_of_medians": float(np.median(meds)),
                       "case": case, "contains_zero": bool(lo <= 0 <= hi), "contains_model": bool(lo <= mm <= hi),
                       "draws_with_a_missing_kept_lc": int((~np.isfinite(blc[:, kept, i])).any(axis=1).sum()),
                       "se_median_kept": float(np.median(se[kept, i])),
                       "model_below_2se_kept": int((model[kept, k] < 2 * se[kept, i]).sum()),
                       "model_below_2se_all": int((model[:, k] < 2 * se[:, i]).sum())}
        summ["by_delay"][dl] = row
    summ["cpu_s"] = time.process_time() - c0
    summ["wall_s"] = time.time() - w0
    summ["provenance"] = {"code_commit": commit, "inputs": [], "results_read": read, "values_read": vread}
    out.mkdir(parents=True)
    (out / "per_day.json").write_text(json.dumps({"provenance": summ["provenance"], "days": per_day}, indent=1))
    (out / "summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps({k: summ[k] for k in ("kept_days", "flips", "by_delay", "cpu_s")}, indent=1))


if __name__ == "__main__":
    main()
