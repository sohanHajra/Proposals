"""Build the Step 0 table and pass or fail for one day from per_symbol.csv.

    python step0/summarize.py 2026-10-01

Writes results/step0/<day>/summary.json. Thresholds are the ones in step0/SPEC.md.
"""
import json
import os
import sys

import numpy as np
import pandas as pd

MIN_UPDATES = 50_000
R_LIMIT = 0.40
MIN_SYMBOLS = 15
MIN_SPAN = 10
DELAYS_MS = [1, 10, 50, 100, 250, 500]
MAJORS = ["btcusdt", "ethusdt", "bnbusdt", "solusdt", "xrpusdt"]


def summarize(day):
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "step0", day)
    sym_dir = os.path.join(base, "symbols")
    if os.path.isdir(sym_dir):  # fresh run: gather the per symbol files into one table
        rows = [json.load(open(os.path.join(sym_dir, f))) for f in sorted(os.listdir(sym_dir))]
        pd.DataFrame(rows).sort_values("symbol").to_csv(os.path.join(base, "per_symbol.csv"), index=False)
    d = pd.read_csv(os.path.join(base, "per_symbol.csv"))
    universe = [x.strip() for x in open(os.path.join(base, "universe.txt")) if x.strip()]
    failed = d[d["error"].notna()] if "error" in d else d.iloc[0:0]
    ok = d[d["error"].isna()] if "error" in d else d
    usable = ok[ok.n_updates >= MIN_UPDATES]

    below_all = usable[np.all([usable[f"r_{t}ms"] < R_LIMIT for t in DELAYS_MS], axis=0)]
    cells = below_all[[f"r_{t}ms" for t in DELAYS_MS]].to_numpy()
    span = float(cells.max() / cells.min()) if len(cells) else 0.0

    out = {
        "day": day,
        "universe": len(universe),
        "failed_files": failed["symbol"].tolist(),
        "usable": int(len(usable)),
        "below_limit_by_delay": {t: int((usable[f"r_{t}ms"] < R_LIMIT).sum()) for t in DELAYS_MS},
        "below_limit_all_delays": int(len(below_all)),
        "below_limit_all_delays_5m_check": int(np.all([usable[f"r5_{t}ms"] < R_LIMIT for t in DELAYS_MS], axis=0).sum()),
        "below_limit_500ms_direct_check": int((usable["direct_r_500ms"] < R_LIMIT).sum()),
        "r_span": span,
        "median_r_100ms": float(usable["r_100ms"].median()),
        "passes": bool(len(below_all) >= MIN_SYMBOLS and span >= MIN_SPAN),
        "by_activity": {},
        "majors": {},
    }
    for floor in (200_000, 1_000_000):
        g = usable[usable.n_updates >= floor]
        out["by_activity"][floor] = {"symbols": int(len(g)),
                                     "below_100ms": int((g.r_100ms < R_LIMIT).sum()),
                                     "below_500ms": int((g.r_500ms < R_LIMIT).sum())}
    s = usable.set_index("symbol")
    for m in MAJORS:
        if m in s.index:
            out["majors"][m] = {f"r_{t}ms": float(s.loc[m, f"r_{t}ms"]) for t in (1, 100, 500)}
    with open(os.path.join(base, "summary.json"), "w") as f:
        json.dump(out, f, indent=1)
    return out


if __name__ == "__main__":
    print(json.dumps(summarize(sys.argv[1]), indent=1))
