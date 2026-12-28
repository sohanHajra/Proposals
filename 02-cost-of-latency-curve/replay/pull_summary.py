"""Bytes taken from the free Tardis files in one sitting, and what the rest of the crypto pull would take.

    python pull_summary.py --log ../results/probe/tardis_pull_2026-12-28.csv --out ../results/probe/tardis_pull_2026-12-28.json

The rest is sized from the drawn symbols' own build days: their mean bytes per day (level 2 plus trades)
times the number of crypto test days. Symbols listed after an older day have no file then, so this
leans high for the 2025 days.
"""

import argparse
import csv
import json
import math
from collections import defaultdict

HELD_OUT = ["2025-12-01"] + [f"2026-{m:02d}-01" for m in range(1, 10)]
FORWARD = ["2027-02-01"]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--log", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--window-hours", type=float, default=45.0)
    a = p.parse_args()
    rows = list(csv.DictReader(open(a.log)))
    total = sum(int(r["bytes"]) for r in rows)
    refused = [r for r in rows if r["http_status"] != "200"]
    drawn = [r for r in rows if r["symbol"] != "BTCUSDT"]
    per_day = defaultdict(int)
    for r in drawn:
        per_day[r["day"]] += int(r["bytes"])
    mean_day = sum(per_day.values()) / len(per_day)
    days = len(HELD_OUT) + len(FORWARD)
    rest = mean_day * days
    windows = math.ceil(rest / total)
    res = {"files": len(rows), "refused": len(refused), "bytes_total": total,
           "bytes_btcusdt_l2": total - sum(int(r["bytes"]) for r in drawn), "bytes_drawn": sum(per_day.values()),
           "drawn_bytes_by_day": dict(per_day), "drawn_mean_bytes_per_day": mean_day,
           "held_out_days": HELD_OUT, "forward_days": FORWARD, "rest_bytes_est": rest,
           "cap_lower_bound_bytes": total if not refused else None,
           "windows_needed_at_most": windows, "window_hours_assumed": a.window_hours,
           "hours_needed_at_most": windows * a.window_hours}
    open(a.out, "w").write(json.dumps(res, indent=1))
    print(json.dumps(res))


if __name__ == "__main__":
    main()
