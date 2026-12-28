"""Counts over the drawn symbols' build day inputs.

    python summarize_v4.py results/build_inputs_v4

Writes summary.json in the same folder: load failures, off grid days, cells with mu dt >= 1 and KSM flags
by delay, r at 100 ms against the draw's mean r groups, and the run's CPU time and peak memory.
"""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import measures  # noqa: E402

DRAW = HERE.parent / "results" / "symbols" / "crypto_draw.json"


def spearman(x, y):
    rx, ry = np.argsort(np.argsort(x)), np.argsort(np.argsort(y))
    return float(np.corrcoef(rx, ry)[0, 1])


def main():
    folder = Path(sys.argv[1])
    out = folder / "summary.json"
    if out.exists():
        sys.exit(f"{out} exists; not writing over it")
    files = sorted(f for f in folder.glob("2026-*_*.json"))
    res = [json.loads(f.read_text()) for f in files]
    ok = [r for r in res if "error" not in r]
    days = sorted({r["day"] for r in res})
    s = {"symbol_days": len(res), "loaded": len(ok),
         "failed": [{"day": r["day"], "symbol": r["symbol"], "error": r["error"]} for r in res if "error" in r],
         "off_grid": [{"day": r["day"], "symbol": r["symbol"], "prices": r["l2_prices_off_grid"]}
                      for r in ok if r["off_grid_flag"]],
         "by_delay": {}}
    for d in map(str, measures.DELAYS_MS):
        mudt = np.array([r["by_delay"][d]["mu_dt"] for r in ok])
        flag = np.array([r["by_delay"][d]["ksm_flag"] for r in ok])
        s["by_delay"][d] = {"mu_dt_at_or_above_1": int(np.sum(mudt >= 1)),
                            "mu_dt_above_ln2": int(np.sum(mudt > np.log(2))),
                            "ksm_flagged": int(flag.sum()), "ksm_flagged_share": float(flag.mean()),
                            "median_share_any": float(np.median([r["by_delay"][d]["mid_changes"]["share_any"]
                                                                 for r in ok])),
                            "r_median": float(np.median([r["by_delay"][d]["r"] for r in ok]))}
    flags = [r["by_delay"][d]["ksm_flag"] for r in ok for d in r["by_delay"]]
    s["ksm_flagged_cells"] = int(sum(flags))
    s["cells"] = len(flags)
    s["ksm_flagged_share"] = sum(flags) / len(flags)

    draw = json.loads(DRAW.read_text())
    by = {(r["day"], r["symbol"]): r for r in ok}
    groups = []
    xs, ys = [], []
    for i, g in enumerate(draw["groups"]):
        mine, theirs = [], []
        for e in g["drawn"]:
            rr = [by[(day, e["symbol"])]["by_delay"]["100"]["r"] for day in days if (day, e["symbol"]) in by]
            if len(rr) == len(days):
                mine.append(float(np.mean(rr)))
                theirs.append(e["mean_r_100ms"])
        xs += theirs
        ys += mine
        groups.append({"group": i + 1, "draw_r_low": g["r_low"], "draw_r_high": g["r_high"],
                       "draw_median_mean_r_100ms": float(np.median(theirs)),
                       "v4_median_mean_r_100ms": float(np.median(mine)),
                       "v4_inside_group_range": int(sum(g["r_low"] <= m <= g["r_high"] for m in mine)),
                       "symbols": len(mine)})
    ratio = np.array(ys) / np.array(xs)
    s["r_vs_draw"] = {"groups": groups, "spearman_60": spearman(np.array(xs), np.array(ys)),
                      "ratio_v4_over_step0": {"median": float(np.median(ratio)), "min": float(ratio.min()),
                                              "max": float(ratio.max())},
                      "note": "v4 r from the level 2 book, local timestamps, listed tick; Step 0 r from book_ticker"}
    runs = [json.loads((folder / f"run_{d}.json").read_text()) for d in days]
    worst = max(ok, key=lambda r: r["cpu_s"])
    s["compute"] = {"cpu_s_total": sum(r["cpu_s"] for r in runs), "wall_s": {r["day"]: r["wall_s"] for r in runs},
                    "peak_rss_mb": {r["day"]: r["peak_rss_mb"] for r in runs},
                    "slowest_symbol_day": {"day": worst["day"], "symbol": worst["symbol"], "cpu_s": worst["cpu_s"]},
                    "note": "one process per day, both days at once on two cores"}
    read = [{"file": f.name, "sha256": hashlib.sha256(f.read_bytes()).hexdigest()} for f in files + [DRAW]]
    c = subprocess.run(["git", "-C", str(HERE), "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
    s["provenance"] = {"code_commit": c.stdout.strip(), "inputs": [], "results_read": read}
    out.write_text(json.dumps(s, indent=1))
    print(json.dumps({k: v for k, v in s.items() if k != "provenance"}, indent=1))


if __name__ == "__main__":
    main()
