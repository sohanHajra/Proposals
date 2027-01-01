"""Counts, timings and medians over the real day replay files.

    python summarize_replay.py --dir results/replay [--timing results/replay_timing] --out results/replay/summary.json
"""

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DELAYS = ("1", "10", "50", "100", "250", "500")


def med(x):
    x = [v for v in x if v is not None]
    return float(np.median(x)) if x else None


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dir", required=True)
    p.add_argument("--timing")
    p.add_argument("--out", required=True)
    a = p.parse_args()
    out = Path(a.out)
    if out.exists():
        sys.exit(f"{out} exists; not writing over it")
    res = build(a.dir, a.timing)
    out.write_text(json.dumps(res, indent=1))
    print(json.dumps({k: res[k] for k in ("symbol_days", "counts", "timing")}, indent=1))


def build(dir_, timing=None):
    """The summary of every results file in dir_, as a dict."""
    a = argparse.Namespace(dir=dir_, timing=timing)
    files = sorted(Path(a.dir).glob("2026-*.json"))
    days = [json.loads(f.read_text()) for f in files]
    units = {}
    for f in sorted(Path(a.dir).glob("units_*.json")):
        u = json.loads(f.read_text())
        units[u["day"]] = {"symbols": u["symbols"], "notional_binds": u["notional_binds"]}
    cpu = np.array([d["cpu_s"] for d in days])
    by = np.array([d["input_bytes"] for d in days], float)
    slope, icept = np.polyfit(by / 1e9, cpu, 1)
    res = {"symbol_days": len(days), "by_day": {k: sum(d["day"] == k for d in days) for k in sorted({d["day"] for d in days})},
           "units": units,
           "counts": {k: int(sum(d[k] for d in days)) for k in ("episodes", "skipped", "short_book",
                                                                 "no_bid_at_decision", "dropped_level_updates",
                                                                 "values_missing", "values")},
           "skipped_max_per_day": int(max(d["skipped"] for d in days)),
           "timing": {"cpu_s_total": float(cpu.sum()), "cpu_s_min": float(cpu.min()), "cpu_s_median": float(np.median(cpu)),
                      "cpu_s_max": float(cpu.max()), "solve_cpu_s_total": float(sum(d["solve_cpu_s"] for d in days)),
                      "peak_rss_mb_max": float(max(d["peak_rss_mb"] for d in days)),
                      "input_gb_total": float(by.sum() / 1e9),
                      "fit_cpu_s_per_gb": float(slope), "fit_cpu_s_at_zero_bytes": float(icept),
                      "heaviest": max(((d["cpu_s"], d["day"], d["symbol"]) for d in days)),
                      "lightest": min(((d["cpu_s"], d["day"], d["symbol"]) for d in days))},
           "medians": {}, "negative_lc": {}}
    def gap(d, q, bt):
        z, c = d["means"][f"zero/{q}{bt}"]["mean"], d["means"]["cross"]["mean"]
        return z - c

    res["v0_not_above_cross"] = {}
    for rule, bt in (("trades_only", ""), ("bid_through", "/bid_through")):
        res["v0_not_above_cross"][rule] = {q: [f"{d['day']} {d['symbol']}" for d in days if gap(d, q, bt) <= 0]
                                           for q in ("front", "random", "back")}
    res["v0_not_above_cross_count"] = {r: {q: len(v) for q, v in x.items()} for r, x in res["v0_not_above_cross"].items()}
    res["v0_not_above_cross_front_by_day"] = {k: sum(v.startswith(k) for v in res["v0_not_above_cross"]["trades_only"]["front"])
                                              for k in res["by_day"]}
    res["zero_latency_one_tick_above_bid"] = sum(d["inputs"]["delta_ticks"] == 1 for d in days)
    res["first_premium_zero_ticks"] = {dl: sum((d["premia"][dl]["first_ticks"] or 0) <= 0 for d in days) for dl in DELAYS}
    runs = [json.loads(f.read_text()) for f in sorted(Path(a.dir).glob("run_*.json"))]
    res["timing"]["wall_s_total"] = float(sum(r["wall_s"] for r in runs))
    res["timing"]["jobs"] = sorted({r["jobs"] for r in runs})
    res["medians_where_v0_above_cross"] = {}
    for rule, bt in (("trades_only", ""), ("bid_through", "/bid_through")):
        keep = [d for d in days if gap(d, "front", bt) > 0]
        res["medians_where_v0_above_cross"][rule] = {
            "symbol_days": len(keep),
            "by_delay": {dl: {"model_section3": med([d["model"][dl]["lc_section3"] for d in keep]),
                              "front/walk": med([d["lc"][f"{dl}ms/front/walk/section3{bt}"]["lc"] for d in keep]),
                              "reprice/front": med([d["lc"][f"reprice/{dl}ms/front{bt}"]["lc"] for d in keep])}
                         for dl in DELAYS}}
    for rule, bt in (("trades_only", ""), ("bid_through", "/bid_through")):
        m = {}
        for dl in DELAYS:
            row = {"model_section3": med([d["model"][dl]["lc_section3"] for d in days]),
                   "model_figure6": med([d["model"][dl]["lc_figure6"] for d in days])}
            for q in ("front", "random", "back"):
                for arr in ("walk", "limit"):
                    row[f"{q}/{arr}"] = med([d["lc"][f"{dl}ms/{q}/{arr}/section3{bt}"]["lc"] for d in days])
                row[f"reprice/{q}"] = med([d["lc"][f"reprice/{dl}ms/{q}{bt}"]["lc"] for d in days])
            m[dl] = row
            res["negative_lc"].setdefault(rule, {})[dl] = {
                "front/walk": int(sum((d["lc"][f"{dl}ms/front/walk/section3{bt}"]["lc"] or 0) < 0 for d in days)),
                "reprice/front": int(sum((d["lc"][f"reprice/{dl}ms/front{bt}"]["lc"] or 0) < 0 for d in days))}
        res["medians"][rule] = m
    if a.timing:
        res["timing_only"] = [{k: d[k] for k in ("day", "symbol", "cpu_s", "replay_cpu_s", "peak_rss_mb", "input_bytes")}
                              for d in (json.loads(f.read_text()) for f in sorted(Path(a.timing).glob("2026-*.json")))]
    top = HERE.parent.parent
    c = subprocess.run(["git", "-C", str(top), "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
    res["provenance"] = {"code_commit": c.stdout.strip(), "inputs": [],
                         "results_read": [{"file": f.name, "sha256": hashlib.sha256(f.read_bytes()).hexdigest()}
                                          for f in files]}
    return res


if __name__ == "__main__":
    main()
