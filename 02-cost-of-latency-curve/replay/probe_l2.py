"""Time and memory for rebuilding one symbol day's book from Tardis incremental_book_L2, trades merged in.

    python probe_l2.py run --l2 F --trades F --tick X --out row.json [--k-work K] [--keep] [--source cryptostruct]
    python probe_l2.py report --rows DIR --out results/probe/l2_probe_<day>.json --inputs F[=MANIFEST] ...
        [--sizes CSV ... --settings K --days D]

Each run is its own process, so its peak RSS is its own. Load times for numba are left out of the wall time.
"""

import argparse
import glob
import hashlib
import json
import resource
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import book  # noqa: E402
import cs_stream  # noqa: E402
import tardis  # noqa: E402


def rss_mb():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0


def warm():
    z = np.zeros(1, dtype=np.int64)
    f = np.zeros(1)
    book.apply(np.zeros(4), np.zeros(4), 0, np.array([-1, -1, 0, 0, 0, 0], dtype=np.int64), z, np.zeros(1, bool),
               np.zeros(1, np.int8), z, f, z, f, np.zeros(1, bool), 0, 1, np.zeros(1), False, z, z, z, 0)


def run(a):
    warm()
    rss_start = rss_mb()
    t0 = time.perf_counter()
    if a.trades:
        tts, tpx, tbuy = tardis.trades(a.trades)
    else:
        tts, tpx, tbuy = np.zeros(0, dtype=np.int64), np.zeros(0), np.zeros(0, dtype=bool)
    tidx = tpx / a.tick
    t_trades = time.perf_counter() - t0
    bk = None
    work = np.full(max(a.k_work, 1), np.inf)
    rows = groups = offgrid = 0
    tp = 0
    cap = 0
    out_ts = out_bb = out_ba = np.zeros(0, dtype=np.int64)
    out_n = 0
    t_read = t_apply = 0.0
    tr = time.perf_counter()
    reader = cs_stream.l2_chunks if a.source == "cryptostruct" else tardis.l2_chunks
    for ts, snap, side, price, amt in reader(a.l2):
        pidx, off = tardis.ticks(price, a.tick)
        offgrid += off
        if bk is None:
            p0 = float(np.median(pidx))
            lo = int(p0 / 5.0)
            bk = book.Book(lo, int(5.0 * p0) - lo + 1)
        if a.keep and out_n + len(ts) > cap:
            cap = max(2 * cap, out_n + len(ts))
            out_ts, out_bb, out_ba = (np.resize(v, cap) for v in (out_ts, out_bb, out_ba))
        t1 = time.perf_counter()
        t_read += t1 - tr
        tp, n2 = book.apply(bk.bid, bk.ask, bk.lo, bk.s, ts, snap, side, pidx, amt, tts, tidx, tbuy, tp,
                            a.k_work, work, a.keep, out_ts, out_bb, out_ba, out_n)
        groups += int(np.count_nonzero(np.diff(ts))) + 1 if not a.keep else n2 - out_n
        out_n = n2
        rows += len(ts)
        tr = time.perf_counter()
        t_apply += tr - t1
    wall = time.perf_counter() - t0
    res = {"l2": Path(a.l2).name, "source": a.source, "trades": Path(a.trades).name if a.trades else None, "tick": a.tick, "k_work": a.k_work,
           "keep": bool(a.keep), "rows": rows, "timestamps_approx": groups, "trades_n": int(len(tts)),
           "buy_trades": int(tbuy.sum()), "offgrid_prices": offgrid, "book_size_per_side": int(bk.bid.size),
           "dropped_out_of_range": int(bk.s[3]), "snapshot_resets": int(bk.s[4]), "crossed_timestamps": int(bk.s[5]),
           "wall_s": wall, "read_s": t_read, "apply_s": t_apply, "trades_read_s": t_trades,
           "rss_start_mb": rss_start, "peak_rss_mb": rss_mb()}
    if a.keep:
        ts, bb, ba = out_ts[:out_n], out_bb[:out_n], out_ba[:out_n]
        ok = (bb > 0) & (ba > 0) & (ba > bb)
        dur = np.diff(ts).astype(float)
        sp = ((ba - bb) * a.tick)[:-1]
        w = ok[:-1]
        res["tw_spread"] = float((sp[w] * dur[w]).sum() / dur[w].sum())
        res["two_sided_share"] = float(dur[w].sum() / dur.sum())
        res["series_mb"] = 3 * 8 * cap / 2**20
        res["timestamps"] = int(out_n)
    Path(a.out).write_text(json.dumps(res, indent=1))
    print(json.dumps(res))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def sizes(path):
    out = {}
    for ln in Path(path).read_text().splitlines():
        sym, _, n = ln.split(",")
        out[sym] = int(n)
    return out


def estimate(runs, size_files, eligible, k_settings, days):
    """Linear in file size from the Tardis runs. Assumptions are written into the output."""
    td = [r for r in runs if r["source"] == "tardis"]
    cs = [r for r in runs if r["source"] == "cryptostruct"]
    l2_bytes = {r["l2"]: r["l2_bytes"] for r in td}
    s_per_byte = float(np.median([r["wall_s"] / l2_bytes[r["l2"]] for r in td]))
    bytes_per_row = float(np.median([l2_bytes[r["l2"]] / r["rows"] for r in td]))
    apply_per_row = float(np.median([r["apply_s"] / r["rows"] for r in cs])) if cs else None
    per_day = {}
    for f in size_files:
        day = Path(f).stem.split("_")[-1]
        sz = sizes(f)
        v = np.array([sz[s] for s in eligible if s in sz], dtype=float)
        top = np.sort(v)[::-1]
        per_day[day] = {"eligible_with_size": int(v.size), "mean_bytes": float(v.mean()),
                        "median_bytes": float(np.median(v)), "max_bytes": float(top[0]),
                        "max_symbol": max(sz, key=lambda s: sz[s] if s in eligible else -1),
                        "draw60_expected_bytes": 60 * float(v.mean()), "heaviest60_bytes": float(top[:60].sum())}
    d60 = float(np.mean([d["draw60_expected_bytes"] for d in per_day.values()]))
    h60 = float(np.mean([d["heaviest60_bytes"] for d in per_day.values()]))
    big = max(d["max_bytes"] for d in per_day.values())
    one_pass = {"draw60_cpu_s_per_day": d60 * s_per_byte, "heaviest60_cpu_s_per_day": h60 * s_per_byte,
                "draw60_cpu_h_all_days": d60 * s_per_byte * days / 3600,
                "heaviest60_cpu_h_all_days": h60 * s_per_byte * days / 3600,
                "largest_file_cpu_s": big * s_per_byte, "largest_file_rows_est": big / bytes_per_row}
    reparse = {k: v * k_settings for k, v in one_pass.items() if k.endswith(("_day", "_days"))}
    cached = None
    if apply_per_row:
        cached = {"draw60_cpu_h_all_days": (d60 * s_per_byte + k_settings * d60 / bytes_per_row * apply_per_row)
                  * days / 3600,
                  "heaviest60_cpu_h_all_days": (h60 * s_per_byte + k_settings * h60 / bytes_per_row * apply_per_row)
                  * days / 3600,
                  "largest_file_parsed_cache_mb": big / bytes_per_row * 26 / 2**20}
    return {"assumptions": {
                "time": "wall time scales with the gzipped L2 file size at the median Tardis rate; trades left out",
                "days": days, "settings_per_symbol_day": k_settings,
                "symbol_days_per_day": 60,
                "draw60": "60 times the mean file size of the eligible symbols, the expectation of a draw "
                          "of six from each of ten equal groups",
                "build_days_stand_in_for_test_days": True,
                "cached": "parse once to arrays of 26 bytes a row, then one pass of the book per setting at the "
                          "CryptoStruct apply rate"},
            "tardis_s_per_byte": s_per_byte, "tardis_bytes_per_row": bytes_per_row,
            "apply_s_per_row": apply_per_row, "per_day": per_day, "one_pass_all_settings": one_pass,
            "reparse_per_setting": reparse, "cached_parse": cached}


def eligible_symbols(days=("2026-10-01", "2026-11-01"), floor=50_000):
    """At least 50,000 book_ticker updates on both build days, as the draft's symbol rule says."""
    import csv
    sets = []
    for day in days:
        with open(HERE.parent / "results" / "step0" / day / "per_symbol.csv") as f:
            sets.append({r["symbol"].upper() for r in csv.DictReader(f)
                         if not r["error"] and r["n_updates"] and float(r["n_updates"]) >= floor})
    return set.intersection(*sets)


def report(a):
    top = HERE.parent.parent
    c = subprocess.run(["git", "-C", str(top), "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
    d = subprocess.run(["git", "-C", str(top), "status", "--porcelain", "--", str(HERE)], capture_output=True,
                       text=True)
    commit = c.stdout.strip() + ("+changes" if d.stdout.strip() else "")
    runs = [json.loads(Path(f).read_text()) for f in sorted(glob.glob(str(Path(a.rows) / "*.json")))]
    inputs = []
    for spec in a.inputs:
        f, _, manifest = spec.partition("=")
        inputs.append({"file": Path(f).name, "sha256": sha256(f), "manifest": manifest or "data/MANIFEST.md"})
        for r in runs:
            if r["l2"] == Path(f).name:
                r["l2_bytes"] = Path(f).stat().st_size
    out = {"runs": runs, "machine": {"cores": 2, "ram_gb": 7}}
    if a.sizes:
        eligible = eligible_symbols()
        out["estimate"] = estimate(runs, a.sizes, eligible, a.settings, a.days)
    out["provenance"] = {"code_commit": commit, "inputs": inputs}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=["run", "report"])
    p.add_argument("--l2")
    p.add_argument("--trades")
    p.add_argument("--source", choices=["tardis", "cryptostruct"], default="tardis")
    p.add_argument("--tick", type=float)
    p.add_argument("--k-work", type=int, default=0)
    p.add_argument("--keep", action="store_true")
    p.add_argument("--out")
    p.add_argument("--rows")
    p.add_argument("--inputs", nargs="*", default=[], help="file or file=manifest")
    p.add_argument("--sizes", nargs="*", default=[])
    p.add_argument("--settings", type=int, default=57)
    p.add_argument("--days", type=int, default=12)
    a = p.parse_args()
    run(a) if a.cmd == "run" else report(a)
