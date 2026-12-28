"""The statistics fixed for the drawn symbols' tick model run in solver/PREDICTIONS_tick.md (2026-12-28).

    python summarize_tick_draw.py results/tick_draw
"""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

NEG = -1e-9
SLOTS = ("path", "net")
KINDS = {"tick_optimal": lambda c, k: c["lc"][k], "brownian_premia": lambda c, k: c["brownian_premia_lc"][k]}


def main():
    folder = Path(sys.argv[1])
    out = folder / "summary.json"
    if out.exists():
        sys.exit(f"{out} exists; not writing over it")
    files = sorted(folder.glob("2026-*_*.json"))
    res = [json.loads(f.read_text()) for f in files]
    days = sorted({r["day"] for r in res})
    s = {"symbol_days": len(res), "by_slot": {}}
    for m in SLOTS:
        row = {}
        for name, get in KINDS.items():
            cells = [get(r["by_delay"][d]["tick"]["measured_jumps"][m], c)
                     for r in res for d in r["by_delay"] for c in ("section3", "figure6")]
            med = {}
            for d in ("1", "500"):
                v = {day: [get(r["by_delay"][d]["tick"]["measured_jumps"][m], "section3") for r in res if r["day"] == day]
                     for day in days}
                per_sym = {}
                for r in res:
                    per_sym.setdefault(r["symbol"], []).append(
                        get(r["by_delay"][d]["tick"]["measured_jumps"][m], "section3"))
                med[d] = {**{day: float(np.median(x)) for day, x in v.items()},
                          "both_days": float(np.median([x for xs in v.values() for x in xs])),
                          "symbol_mean_of_days": float(np.median([np.mean(x) for x in per_sym.values()]))}
            row[name] = {"cells": len(cells), "negative_cells": int(sum(x < NEG for x in cells)),
                         "min": float(min(cells)), "median_section3": med}
        s["by_slot"][m] = row
    bl = {d: float(np.median([r["by_delay"][d]["brownian"]["lc"]["section3"] for r in res])) for d in ("1", "500")}
    s["brownian_lc_median_section3_both_days"] = bl
    runs = [json.loads((folder / f"run_{d}.json").read_text()) for d in days]
    s["compute"] = {"cpu_s_total": sum(r["cpu_s"] for r in runs), "peak_rss_mb": {r["day"]: r["peak_rss_mb"] for r in runs}}
    read = [{"file": f.name, "sha256": hashlib.sha256(f.read_bytes()).hexdigest()} for f in files]
    c = subprocess.run(["git", "-C", str(folder), "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
    s["provenance"] = {"code_commit": c.stdout.strip(), "inputs": [], "results_read": read}
    out.write_text(json.dumps(s, indent=1))
    print(json.dumps({k: v for k, v in s.items() if k != "provenance"}, indent=1))


if __name__ == "__main__":
    main()
