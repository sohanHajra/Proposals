"""The summary of the replay under the rules decided on 2026-12-31 (replay README): everything
summarize_replay.py gives for the primary (resend keep), then the same medians for resend reset, the B
sensitivity at 1 and 10 ms, and the counters.

    python summarize_replay_v2.py --dir results/replay_v2 --out results/replay_v2/summary.json
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import summarize_replay as S  # noqa: E402

DELAYS = S.DELAYS
QUEUES = ("front", "random", "back")
COLS = ("same_price_landings_resting", "fills_at_own_price", "fills_from_above", "dedupes")


def gap(d, q, sfx=""):
    return d["means"][f"zero/{q}{sfx}"]["mean"] - d["means"]["cross"]["mean"]


def variant(days, rs, dd):
    """Trades only fills, walk the book: days where V(0) isn't above V(cross) per queue, and on the days
    where it is (front), the median measured and model LC by delay, with the repricing arm beside it."""
    zs = f"/dd{dd}" if dd else ""
    out = {"v0_not_above_cross_count": {q: sum(gap(d, q, zs) <= 0 for d in days) for q in QUEUES}}
    keep = [d for d in days if gap(d, "front", zs) > 0]
    out["days_v0_above_cross_front"] = len(keep)
    by = {}
    for dl in DELAYS:
        row = {"model_section3": S.med([d["model"][dl]["lc_section3"] for d in keep])}
        for q in QUEUES:
            k = f"{dl}ms/{q}/walk/section3{rs}{zs}"
            row[f"{q}/walk"] = S.med([d["lc"][k]["lc"] for d in keep])
            row[f"{q}/walk_all_days"] = S.med([d["lc"][k]["lc"] for d in days])
        if not dd:
            row["reprice/front"] = S.med([d["lc"][f"reprice/{dl}ms/front"]["lc"] for d in keep])
        by[dl] = row
    out["by_delay_where_v0_above_cross"] = by
    return out


def counters(days, key):
    c = [d["counts"]["by_setting"][key] for d in days]
    per_ep = [x[0] / d["counts"]["episodes_run"] for x, d in zip(c, days)]
    return {"same_price_landings_resting_per_episode_median": S.med(per_ep),
            "totals": {n: int(sum(x[i] for x in c)) for i, n in enumerate(COLS)}}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dir", required=True)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    out = Path(a.out)
    if out.exists():
        sys.exit(f"{out} exists; not writing over it")
    res = S.build(a.dir)
    days = [json.loads(f.read_text()) for f in sorted(Path(a.dir).glob("2026-*.json"))]
    if any(d["rules"]["settings"] != "v2" for d in days):
        sys.exit("a results file wasn't run with --v2")
    res["rules"] = {"primary": "resend keep for the delayed trader, no dedupe",
                    "beside": ["resend reset", "dedupe 1 ms", "dedupe 10 ms"],
                    "settings_per_day": sorted({d["settings"] for d in days})}
    v = {"keep": variant(days, "", None), "reset": variant(days, "/reset", None)}
    for w in (1, 10):
        v[f"dedupe_{w}ms"] = variant(days, "", w)
    res["trades_only_walk"] = v
    cnt = {"zero/front": counters(days, "zero/front")}
    for dl in DELAYS:
        for rs, nm in (("", "keep"), ("/reset", "reset")):
            cnt[f"{dl}ms/front/walk/{nm}"] = counters(days, f"{dl}ms/front/walk/section3{rs}")
    for w in (1, 10):
        cnt[f"zero/front/dd{w}"] = counters(days, f"zero/front/dd{w}")
        for dl in DELAYS:
            cnt[f"{dl}ms/front/walk/keep/dd{w}"] = counters(days, f"{dl}ms/front/walk/section3/dd{w}")
    res["counters_trades_only"] = cnt
    out.write_text(json.dumps(res, indent=1))
    print(json.dumps({k: res[k] for k in ("symbol_days", "counts", "timing", "trades_only_walk")}, indent=1))


if __name__ == "__main__":
    main()
