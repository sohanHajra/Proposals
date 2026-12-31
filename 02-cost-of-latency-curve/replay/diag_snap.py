"""Check 5, second half: does any snapshot after the opening one span more than one local timestamp?

The engine acts only between timestamps, so a snapshot written within one timestamp is whole before any
trader reads it. The counted replay in diag_1ms.py found the later snapshots but couldn't see their spans.

    python diag_snap.py --raw DIR --out ../results/diag_1ms/check5_snapshot_spans.json
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tardis  # noqa: E402
from diag_1ms import MANIFEST, commit_stamp  # noqa: E402

ROOT = HERE.parent


def spans(path):
    """Every run of snapshot rows: first local ts, rows, distinct local timestamps, last ts."""
    out, cur, prev_snap = [], None, False
    for df in pd.read_csv(path, usecols=["local_timestamp", "is_snapshot"], chunksize=4_000_000,
                          dtype={"local_timestamp": np.int64}, true_values=["true"], false_values=["false"]):
        t = df["local_timestamp"].to_numpy()
        s = df["is_snapshot"].to_numpy(dtype=bool)
        # run boundaries inside the chunk
        edges = np.flatnonzero(np.diff(np.concatenate([[prev_snap], s]).astype(np.int8)))
        bounds = np.concatenate([[0], edges, [len(s)]])
        for a, b in zip(bounds[:-1], bounds[1:]):
            if a == b:
                continue
            if s[a]:
                tt = t[a:b]
                if cur is None:
                    cur = [int(tt[0]), 0, set(), 0]
                cur[1] += int(b - a)
                cur[2].update(np.unique(tt).tolist())
                cur[3] = int(tt[-1])
            elif cur is not None:
                out.append({"first_us": cur[0], "rows": cur[1], "timestamps": len(cur[2]), "last_us": cur[3]})
                cur = None
        prev_snap = bool(s[-1])
    if cur is not None:
        out.append({"first_us": cur[0], "rows": cur[1], "timestamps": len(cur[2]), "last_us": cur[3]})
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--raw", required=True)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    out = Path(a.out)
    if out.exists():
        sys.exit(f"{out} exists")
    rows = tardis.manifest_rows(tardis.committed_manifest(MANIFEST))
    res = {}
    for f in sorted((ROOT / "results" / "diag_1ms").glob("2026-*.json")):
        d = json.loads(f.read_text())
        if d["check5"]["after_opening"] == 0:
            continue
        n = tardis.file_name("incremental_book_L2", d["day"], d["symbol"])
        raw = Path(a.raw) / n
        if rows.get(n) != (raw.stat().st_size, tardis.sha256(raw)):
            raise ValueError(f"{n} has no matching manifest row at HEAD")
        res[f.stem] = spans(raw)
    later = [s for v in res.values() for s in v[1:]]
    body = {"symbol_days": len(res), "later_snapshots": len(later),
            "later_spanning_more_than_one_timestamp": sum(s["timestamps"] > 1 for s in later),
            "later_max_timestamps": max((s["timestamps"] for s in later), default=0),
            "later_max_span_us": max((s["last_us"] - s["first_us"] for s in later), default=0),
            "opening_spanning_more_than_one_timestamp": sum(v[0]["timestamps"] > 1 for v in res.values()),
            "by_symbol_day": res, "provenance": {"code_commit": commit_stamp()}}
    out.write_text(json.dumps(body, indent=1))
    print(json.dumps({k: v for k, v in body.items() if k != "by_symbol_day"}))


if __name__ == "__main__":
    main()
