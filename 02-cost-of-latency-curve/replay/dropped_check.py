"""How close to the touch the level updates the book drops come, for every drawn symbol on one build day.
The rule is the last section of RECOVERY_TEST.md: a symbol day passes if no dropped update is within half
the touch price.

    python dropped_check.py DAY --raw DIR --info exchangeInfo.json --out results/dropped

The book array and its bounds are the ones the replay uses (fast_engine.bounds on the first chunk). A dropped
update's distance is taken from the nearer side of the touch once its timestamp has been applied, as a
fraction of that side's price. One with no touch to measure from can't be shown to pass, so it counts against.
"""

import argparse
import datetime as dt
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from numba import njit

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_draw  # noqa: E402
import fast_engine  # noqa: E402
import non_crypto  # noqa: E402
import tardis  # noqa: E402

ROOT = HERE.parent

# g as in fast_engine, then: dropped, no touch, within half, dropped below the array, above it
N_S = 5


@njit(cache=True)
def scan(ts, snap, side, pidx, amt, bid, ask, lo, g, st, best, pend, npend):
    """best[0] is the smallest fraction seen so far. pend holds the dropped prices of the open timestamp."""
    n = ts.shape[0]
    size = bid.shape[0]
    for i in range(n):
        j = pidx[i] - lo
        if j < 0 or j >= size:
            pend[npend] = pidx[i]
            npend += 1
            st[0] += 1
            if j < 0:
                st[3] += 1
            else:
                st[4] += 1
        fast_engine._set_level(bid, ask, g, side[i], j, amt[i], snap[i])
        if i < n - 1 and ts[i + 1] == ts[i]:
            continue
        if npend == 0:
            continue
        bb = g[fast_engine.G_BB] + lo if g[fast_engine.G_BB] >= 0 else -1
        ba = g[fast_engine.G_BA] + lo if g[fast_engine.G_BA] >= 0 else -1
        for k in range(npend):
            p = pend[k]
            f = np.inf
            if bb > 0:
                f = min(f, abs(p - bb) / bb)
            if ba > 0:
                f = min(f, abs(p - ba) / ba)
            if f == np.inf:
                st[1] += 1
                continue
            if f < 0.5:
                st[2] += 1
            if f < best[0]:
                best[0] = f
        npend = 0
    return npend


def one(files, tick):
    l2 = files["incremental_book_L2"]
    if l2 is None:
        raise FileNotFoundError("level 2 file missing")
    bid = ask = g = None
    st = np.zeros(N_S, np.int64)
    best = np.array([np.inf])
    npend = 0
    carry = None
    rows = 0
    for ts, snap, side, price, amt in l2:
        pidx, _ = tardis.ticks(price, tick)
        if bid is None:
            lo, size = fast_engine.bounds(pidx)
            bid, ask = np.zeros(size), np.zeros(size)
            g = np.zeros(fast_engine.N_G, np.int64)
            g[[fast_engine.G_CUR, fast_engine.G_BB, fast_engine.G_BA, fast_engine.G_HI]] = -1
            g[fast_engine.G_LO] = size
            pend = np.zeros(1 << 16, np.int64)
        if carry is not None:
            ts, snap, side, pidx, amt = (np.concatenate([c, r]) for c, r in zip(carry, (ts, snap, side, pidx, amt)))
        # hold the last timestamp back so it is judged whole
        keep = ts < ts[-1]
        carry = tuple(r[~keep] for r in (ts, snap, side, pidx, amt))
        a = tuple(r[keep] for r in (ts, snap, side, pidx, amt))
        if len(pend) < len(a[0]) + 1:
            pend = np.zeros(len(a[0]) + 1, np.int64)
        rows += len(a[0])
        npend = scan(*a, bid, ask, lo, g, st, best, pend, npend)
    if len(pend) < len(carry[0]) + 1:
        pend = np.zeros(len(carry[0]) + 1, np.int64)
    rows += len(carry[0])
    npend = scan(*carry, bid, ask, lo, g, st, best, pend, npend)
    assert npend == 0
    return {"rows": rows, "array_lo_ticks": lo, "array_size": int(size), "dropped": int(st[0]),
            "dropped_below_array": int(st[3]), "dropped_above_array": int(st[4]), "no_touch": int(st[1]),
            "within_half_touch": int(st[2]), "min_fraction_of_touch": None if best[0] == np.inf else float(best[0]),
            "pass": bool(st[2] == 0 and st[1] == 0)}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("day", choices=("2026-10-01", "2026-11-01"))
    p.add_argument("--raw", required=True)
    p.add_argument("--info", required=True)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    out = Path(a.out)
    if out.exists() and any(out.glob(f"{a.day}_*.json")):
        sys.exit(f"{out} already has {a.day} files; not writing over them")
    syms = [s["symbol"] for g in json.loads(build_draw.DRAW.read_text())["groups"] for s in g["drawn"]]
    info_raw = Path(a.info).read_bytes()
    meta = {c["symbol"]: c for c in json.loads(info_raw)["symbols"]}
    rows = tardis.manifest_rows(tardis.committed_manifest(build_draw.MANIFEST))
    top = ROOT.parent
    c = subprocess.run(["git", "-C", str(top), "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
    dirty = subprocess.run(["git", "-C", str(top), "status", "--porcelain", "--", str(HERE)], capture_output=True,
                           text=True)
    commit = c.stdout.strip() + ("+changes" if dirty.stdout.strip() else "")
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.process_time()
    done = []
    for sym, files in tardis.stream_day(a.day, syms, a.raw, build_draw.MANIFEST, kinds=("incremental_book_L2",)):
        c0 = time.process_time()
        try:
            res = one(files, non_crypto.tick_size(meta[sym]))
        except Exception as e:  # noqa: BLE001
            res = {"error": f"{type(e).__name__}: {e}", "pass": None}
        name = tardis.file_name("incremental_book_L2", a.day, sym)
        res = {"day": a.day, "symbol": sym, "tick": non_crypto.tick_size(meta[sym]), **res,
               "cpu_s": time.process_time() - c0,
               "provenance": {"code_commit": commit,
                              "inputs": [{"file": name, "sha256": rows.get(name, (0, None))[1],
                                          "manifest": "data/MANIFEST.md"},
                                         {"file": Path(a.info).name,
                                          "sha256": tardis.hashlib.sha256(info_raw).hexdigest(),
                                          "manifest": "data/MANIFEST.md"}]}}
        (out / f"{a.day}_{sym}.json").write_text(json.dumps(res, indent=1))
        done.append(res)
        print(sym, res.get("dropped"), res.get("min_fraction_of_touch"), res["pass"], flush=True)
    run = {"day": a.day, "symbol_days": len(done), "passed": sum(1 for r in done if r["pass"]),
           "failed": [r["symbol"] for r in done if r["pass"] is False],
           "errors": [r["symbol"] for r in done if r["pass"] is None],
           "cpu_s": time.process_time() - t0, "code_commit": commit,
           "run_on": dt.date.today().isoformat()}
    (out / f"run_{a.day}.json").write_text(json.dumps(run, indent=1))
    print(json.dumps(run))


if __name__ == "__main__":
    main()
