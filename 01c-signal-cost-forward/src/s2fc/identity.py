"""C1 on 2026-09-01 through the 01.c runner against 01.b's stored build result.

Reads results/build/cryptostruct_BTCUSDT_2026-09-01/c1.json, written by the c1 unit of s2fc.run on
the build day, and 01.b's c1.json for the same day as it is at tag v0.1-signal-cost-confirm. Every
number under C1 has to be equal, compared as stored (the same JSON text for each number), and so do
the threshold and the feed gap count. Writes results/build/identity_2026-09-01.json.

  python -m s2fc.identity
"""
import hashlib
import json
import subprocess
import sys

from .paths import REPO, RESULTS, S2FB_TAG, BUILD_DAY

B01 = f"01b-signal-cost-confirm/results/build/cryptostruct_BTCUSDT_{BUILD_DAY}/c1.json"
MINE = RESULTS / "build" / f"cryptostruct_BTCUSDT_{BUILD_DAY}" / "c1.json"
OUT = RESULTS / "build" / f"identity_{BUILD_DAY}.json"


def leaves(x, path=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from leaves(v, f"{path}.{k}" if path else k)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from leaves(v, f"{path}[{i}]")
    else:
        yield path, x


def compare(stored, mine):
    a = dict(leaves(stored)); b = dict(leaves(mine))
    diff = [k for k in sorted(set(a) | set(b)) if k not in a or k not in b or json.dumps(a[k]) != json.dumps(b[k])]
    return len(a), diff


def main():
    raw = subprocess.run(["git", "-C", str(REPO), "show", f"{S2FB_TAG}:{B01}"], capture_output=True, check=True).stdout
    stored = json.loads(raw)
    mine_raw = MINE.read_bytes()
    mine = json.loads(mine_raw)
    n, diff = compare(stored["C1"], mine["C1"])
    same_top = {k: stored[k] == mine[k] for k in ("threshold_abs_imbalance", "feed_gaps_over_1s")}
    w0, w1 = stored["C1"]["walk"], mine["C1"]["walk"]
    out = dict(day=BUILD_DAY,
               stored=dict(file=f"{S2FB_TAG}:{B01}", sha256=hashlib.sha256(raw).hexdigest()),
               mine=dict(file=str(MINE.relative_to(RESULTS.parent)), sha256=hashlib.sha256(mine_raw).hexdigest()),
               numbers_compared_under_C1=n, numbers_that_differ=diff, top_level_same=same_top,
               dropped_start_of_data=mine["dropped_start_of_data"],
               slope=dict(stored=w0["slope_bps_per_logms"], mine=w1["slope_bps_per_logms"]),
               mean_dS_500ms=dict(stored=w0["mean_dS_500ms"], mine=w1["mean_dS_500ms"]),
               n_decisions=dict(stored=stored["C1"]["n_decisions"], mine=mine["C1"]["n_decisions"]),
               frozen_code_checks=mine["frozen_code_checks"])
    out["identical"] = not diff and all(same_top.values())
    OUT.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
    return 0 if out["identical"] else 1


if __name__ == "__main__":
    sys.exit(main())
