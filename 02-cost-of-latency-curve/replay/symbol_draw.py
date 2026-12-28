"""Crypto symbol draw from the Step 0 tables of the two build days.

    python symbol_draw.py --split SPLIT [--exclude FILE] --out results/symbols/crypto_draw.json

Eligible: no download error and at least 50,000 book_ticker updates on both build days. Ranked by the
mean over the two days of Step 0's r at 100 ms, cut into ten groups, six drawn from each with seed
20261128. How the groups are cut when the count isn't a multiple of ten is the --split choice:
  front  the first (lowest r) groups take the extra symbols, as numpy.array_split does
  back   the last (highest r) groups take them
Refuses to write over a draw that exists, so it runs once.
"""

import argparse
import csv
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
BUILD_DAYS = ("2026-10-01", "2026-11-01")
FLOOR = 50_000
SEED = 20261128
GROUPS, PER_GROUP = 10, 6


def read_day(path):
    with open(path) as f:
        return {r["symbol"].upper(): r for r in csv.DictReader(f)}


def eligible(tables, floor=FLOOR, exclude=()):
    """Symbol -> mean r at 100 ms, for symbols passing the floor on every day."""
    syms = set.intersection(*(set(t) for t in tables)) - set(exclude)
    out = {}
    for s in syms:
        rows = [t[s] for t in tables]
        if all(not r["error"] and r["n_updates"] and float(r["n_updates"]) >= floor for r in rows):
            out[s] = float(np.mean([float(r["r_100ms"]) for r in rows]))
    return out


def ranked(rmap):
    # ties in r, if any, go by symbol name
    return sorted(rmap, key=lambda s: (rmap[s], s))


def cut(order, split, k=GROUPS):
    n = len(order)
    base, extra = divmod(n, k)
    if split == "front":
        sizes = [base + (i < extra) for i in range(k)]
    elif split == "back":
        sizes = [base + (i >= k - extra) for i in range(k)]
    else:
        raise ValueError(split)
    edges = np.r_[0, np.cumsum(sizes)]
    return [order[edges[i]:edges[i + 1]] for i in range(k)]


def draw(groups, seed=SEED, per=PER_GROUP):
    """One generator, groups taken from lowest r up, members in rank order, six without replacement each."""
    rng = np.random.default_rng(seed)
    out = []
    for g in groups:
        pick = rng.choice(len(g), size=per, replace=False)
        out.append([g[i] for i in sorted(pick)])
    return out


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def code_commit():
    top = HERE.parent.parent
    c = subprocess.run(["git", "-C", str(top), "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
    d = subprocess.run(["git", "-C", str(top), "status", "--porcelain", "--", str(HERE),
                        str(HERE.parent / "results" / "step0")], capture_output=True, text=True)
    return c.stdout.strip() + ("+changes" if d.stdout.strip() else "")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--split", required=True, choices=("front", "back"))
    p.add_argument("--exclude", help="file with one symbol per line left out before ranking")
    p.add_argument("--out", required=True)
    a = p.parse_args()
    out = Path(a.out)
    if out.exists():
        sys.exit(f"{out} exists; the draw runs once")
    files = [HERE.parent / "results" / "step0" / d / "per_symbol.csv" for d in BUILD_DAYS]
    exclude = [l.strip().upper() for l in open(a.exclude)] if a.exclude else []
    exclude = [s for s in exclude if s]
    rmap = eligible([read_day(f) for f in files], exclude=exclude)
    groups = cut(ranked(rmap), a.split)
    picks = draw(groups)
    res = {"build_days": BUILD_DAYS, "floor": FLOOR, "seed": SEED, "split": a.split, "excluded": exclude,
           "eligible": len(rmap), "group_sizes": [len(g) for g in groups],
           "groups": [{"r_low": rmap[g[0]], "r_high": rmap[g[-1]], "drawn": [{"symbol": s, "mean_r_100ms": rmap[s]}
                                                                           for s in pk]}
                      for g, pk in zip(groups, picks)],
           "symbols": [s for pk in picks for s in pk],
           "provenance": {"code_commit": code_commit(),
                          "inputs": [{"file": str(f.relative_to(HERE.parent)), "sha256": sha256(f)} for f in files]}}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1))
    print(len(res["symbols"]), res["group_sizes"])


if __name__ == "__main__":
    main()
