"""Build day inputs for every drawn crypto symbol: sigma, delta, mu, r, lambda, the day's jump law and the
mid changes per window, from Tardis level 2 and trades files streamed one symbol at a time.

    python build_draw.py DAY --raw DIR --info exchangeInfo.json --out results/build_inputs_v4

The tick is Binance's listed tickSize. A symbol day with level prices off that grid is flagged, not changed.
A symbol day that fails to load is written with its error and the run goes on. Refuses to write into an
output folder that already holds this day's files.
"""

import argparse
import datetime as dt
import json
import math
import resource
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_inputs  # noqa: E402
import measures  # noqa: E402
import non_crypto  # noqa: E402
import tardis  # noqa: E402

ROOT = HERE.parent
MANIFEST = ROOT / "data" / "MANIFEST.md"
DRAW = ROOT / "results" / "symbols" / "crypto_draw.json"


def peak_mb():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024


def one(day, day0, sym, files, tick):
    l2, tr = files["incremental_book_L2"], files["trades"]
    if l2 is None or tr is None:
        raise FileNotFoundError("level 2 or trades file missing")
    t, bid, ask, off, st = build_inputs.from_l2_chunks(l2, tick)
    mid = (bid + ask) / 2
    tt, tpx, buy, tex = tr
    sig = measures.sigma_per_sqrt_s(t, mid, day0)
    delta = build_inputs.tw_spread(t, bid, ask, day0)
    mu = measures.mu_buy_orders(tt, tex, buy, day0)
    halves, off_half, noise = measures.mid_changes(t, mid, day0, tick)
    sizes, counts = np.unique(np.abs(halves), return_counts=True)
    ksm = measures.ticks_in_window(t, mid, day0, tick=tick)
    res = {"day": day, "symbol": sym, "mid_from": "incremental_book_L2", "tick": tick,
           "tick_from": "exchangeInfo tickSize", "l2_prices_off_grid": off, "off_grid_flag": off > 0,
           "book": st, "touch_rows": int(t.size), "trade_rows": int(tt.size),
           "sigma_per_sqrt_s": sig, "sigma_day_1m": sig * math.sqrt(measures.DAY_S), "delta": delta,
           "mu_buy_per_s": mu, "mu_buy_rows_per_s": measures.mu_buy(tt, buy, day0),
           "orders_not_monotone": measures.runs_not_monotone(tex, buy, tpx),
           "lam_per_s": halves.size / measures.DAY_S, "mid_changes": measures.describe(halves),
           "largest_distance_from_half_tick_grid": off_half, "float_noise_changes_left_out": noise,
           "jump_law_half_ticks": [[int(k), int(c)] for k, c in zip(sizes, counts)], "by_delay": {}}
    res["mid_changes"]["sum_sq_per_s"] = float(np.sum((halves * tick / 2) ** 2)) / measures.DAY_S
    for d in measures.DELAYS_MS:
        x = mu * d / 1000
        res["by_delay"][str(d)] = {"r": sig * math.sqrt(d / 1000) / delta, "mu_dt": x,
                                   "mu_dt_above_ln2": x > math.log(2), "mu_dt_at_or_above_1": x >= 1,
                                   "mid_changes": ksm[d], "ksm_flag": ksm[d]["flag_mean_below_1"]}
    return res


def main():
    p = argparse.ArgumentParser()
    p.add_argument("day", choices=build_inputs.BUILD_DAYS)
    p.add_argument("--raw", required=True)
    p.add_argument("--info", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--symbols", nargs="*", help="a subset of the draw, for trying the code")
    a = p.parse_args()
    out = Path(a.out)
    if out.exists() and any(out.glob(f"{a.day}_*.json")):
        sys.exit(f"{out} already has {a.day} files; not writing over them")
    syms = [s["symbol"] for g in json.loads(DRAW.read_text())["groups"] for s in g["drawn"]]
    if a.symbols:
        syms = [s for s in syms if s in set(a.symbols)]
    info_raw = Path(a.info).read_bytes()
    meta = {c["symbol"]: c for c in json.loads(info_raw)["symbols"]}
    rows = tardis.manifest_rows(tardis.committed_manifest(MANIFEST))
    day0 = int(dt.datetime.strptime(a.day, "%Y-%m-%d").replace(tzinfo=dt.timezone.utc).timestamp()) * 1_000_000
    top = ROOT.parent
    c = subprocess.run(["git", "-C", str(top), "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
    dirty = subprocess.run(["git", "-C", str(top), "status", "--porcelain", "--", str(HERE)], capture_output=True,
                           text=True)
    commit = c.stdout.strip() + ("+changes" if dirty.stdout.strip() else "")
    out.mkdir(parents=True, exist_ok=True)
    stream = tardis.stream_day(a.day, syms, a.raw, MANIFEST)
    done = []
    cpu0, wall0 = time.process_time(), time.time()
    for sym in syms:
        c0, w0 = time.process_time(), time.time()
        try:
            s, files = next(stream)
            res = one(a.day, day0, s, files, non_crypto.tick_size(meta[s]))
        except StopIteration:
            raise
        except Exception as e:  # noqa: BLE001
            res = {"day": a.day, "symbol": sym, "error": f"{type(e).__name__}: {e}"}
            stream = tardis.stream_day(a.day, syms[syms.index(sym) + 1:], a.raw, MANIFEST)
        res["cpu_s"] = time.process_time() - c0
        res["wall_s"] = time.time() - w0
        res["peak_rss_mb_so_far"] = peak_mb()
        names = [tardis.file_name(k, a.day, sym) for k in tardis.KINDS]
        res["provenance"] = {"code_commit": commit,
                             "inputs": [{"file": n, "sha256": rows[n][1] if n in rows else None,
                                         "manifest": "data/MANIFEST.md"} for n in names]
                             + [{"file": Path(a.info).name, "sha256": tardis.hashlib.sha256(info_raw).hexdigest(),
                                 "manifest": "data/MANIFEST.md"}]}
        (out / f"{a.day}_{sym}.json").write_text(json.dumps(res, indent=1))
        done.append(sym)
        print(sym, res.get("error", ""), round(res["cpu_s"], 1), round(res["peak_rss_mb_so_far"]), flush=True)
    run = {"day": a.day, "symbols": len(done), "cpu_s": time.process_time() - cpu0, "wall_s": time.time() - wall0,
           "peak_rss_mb": peak_mb(), "code_commit": commit}
    (out / f"run_{a.day}.json").write_text(json.dumps(run, indent=1))
    print(json.dumps(run))


if __name__ == "__main__":
    main()
