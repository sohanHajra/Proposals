"""The compiled engine against engine.py on two real windows of BTCUSDT 2026-10-01, the time each takes,
and the compiled engine on the whole day.

    python time_fast.py --raw DIR --out results/fast_engine/check.json [--skip-day]
"""

import argparse
import json
import resource
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import engine as E  # noqa: E402
import fast_engine as F  # noqa: E402
import real_window as RW  # noqa: E402
import tardis  # noqa: E402

ROOT = HERE.parent
DAY0 = 1790812800 * 1_000_000
L2 = "binance-futures_incremental_book_L2_2026-10-01_BTCUSDT.csv.gz"
TR = "binance-futures_trades_2026-10-01_BTCUSDT.csv.gz"
# build_inputs_v3/2026-10-01_BTCUSDT.json
SIGMA, DELTA, MU, TICK = 5.442835313510759, 0.10098782425765215, 3.7667592592592594, 0.1
# exchangeInfo 2026-12-28: minQty 0.001, stepSize 0.001, notional 50
MIN_QTY, STEP, NOTIONAL = 0.001, 0.001, 50.0


def cpu():
    r = resource.getrusage(resource.RUSAGE_SELF)
    return r.ru_utime + r.ru_stime


def peak_mb():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024


def settings_all():
    st = [E.Setting("cross")]
    for bt in (False, True):
        st += [E.Setting("zero", queue=q, bid_through=bt) for q in E.RULES]
        st += [E.Setting("delay", d, q, a, c, bt) for d in RW.DELAYS_MS for q in E.RULES for a in E.ARRIVALS
               for c in ("section3", "figure6")]
    return st


def compare(a, b):
    out = {"identical": True, "max_abs_diff": 0.0, "nan_mismatch": 0, "values": 0}
    for k in a["values"]:
        x, y = np.asarray(a["values"][k], float), np.asarray(b["values"][k], float)
        out["nan_mismatch"] += int(np.sum(np.isnan(x) != np.isnan(y)))
        ok = ~np.isnan(x) & ~np.isnan(y)
        out["values"] += int(ok.sum())
        if ok.any():
            out["max_abs_diff"] = max(out["max_abs_diff"], float(np.max(np.abs(x[ok] - y[ok]))))
            out["identical"] &= bool(np.array_equal(x[ok], y[ok]))
    out["identical"] &= out["nan_mismatch"] == 0
    for k in ("skipped", "short_book", "no_bid_at_decision"):
        out[k] = [a[k], b[k]]
        out["identical"] &= a[k] == b[k]
    return out


def one_window(raw, t_from, t_to, prem, st):
    ev, lo, size = RW.window(raw / L2, raw / TR, TICK, t_from, t_to)
    qty = RW.unit(RW.first_touch_mid(ev, TICK), MIN_QTY, STEP, NOTIONAL)
    eps = [t for t in range(DAY0, DAY0 + 86_400_000_000, 30_000_000) if t >= t_from and t + 10_600_000 < t_to]
    F.run_day(ev, DAY0, TICK, DELTA, prem, st[:3], qty=qty, episodes=eps[:1], lo=lo, size=size)  # compile
    c, w = cpu(), time.perf_counter()
    b = F.run_day(ev, DAY0, TICK, DELTA, prem, st, qty=qty, episodes=eps, lo=lo, size=size)
    fc, fw = cpu() - c, time.perf_counter() - w
    c, w = cpu(), time.perf_counter()
    a = E.run_day(ev, DAY0, TICK, DELTA, prem, st, qty=qty, episodes=eps)
    pc, pw = cpu() - c, time.perf_counter() - w
    return {"from_us": t_from, "to_us": t_to, "events": int(len(ev["ts"])), "episodes": len(eps), "qty": qty,
            "settings": len(st), "dropped_in_compiled_book": b["dropped"], "compare": compare(a, b),
            "plain_cpu_s": pc, "plain_wall_s": pw, "compiled_cpu_s": fc, "compiled_wall_s": fw}


def whole_day(raw, prem):
    st = E.default_settings() + [s for s in E.default_settings(bid_through=True) if s.trader != "cross"]
    c0, w0 = cpu(), time.perf_counter()
    tr = RW.trades_with_amount(raw / TR)
    run, engine_s, feeds = None, 0.0, 0
    for ev, last, first in F.stream(tardis.l2_chunks(raw / L2), tr, TICK):
        if run is None:
            lo, size = F.bounds(first)
            qty = RW.unit(RW.first_touch_mid(ev, TICK), MIN_QTY, STEP, NOTIONAL)
            eps = [DAY0 + k * 30_000_000 for k in range(2880)]
            run = F.FastRun(st, prem, TICK, DELTA, eps, lo, size, qty)
        t = time.perf_counter()
        run.feed(ev, final=last)
        engine_s += time.perf_counter() - t
        feeds += 1
    res = run.result()
    v = np.array([res["values"][k] for k in run.keys])
    return {"settings": len(st), "qty": qty, "episodes": res["episodes"], "skipped": res["skipped"],
            "short_book": res["short_book"], "no_bid_at_decision": res["no_bid_at_decision"],
            "dropped": res["dropped"], "values_nan": int(np.isnan(v).sum()), "values": int(v.size), "feeds": feeds,
            "cpu_s": cpu() - c0, "wall_s": time.perf_counter() - w0, "engine_wall_s": engine_s,
            "peak_rss_mb": peak_mb()}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--raw", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--skip-day", action="store_true")
    a = p.parse_args()
    out = Path(a.out)
    if out.exists():
        sys.exit(f"{out} exists; not writing over it")
    raw = Path(a.raw)
    rows = tardis.manifest_rows(tardis.committed_manifest(ROOT / "data" / "MANIFEST.md"))
    for f in (L2, TR):
        if rows.get(f) != ((raw / f).stat().st_size, tardis.sha256(raw / f)):
            sys.exit(f"{f} has no matching manifest row")
    prem, lcs = RW.premia(SIGMA, DELTA, MU)
    st = settings_all()
    res = {"symbol_day": "BTCUSDT 2026-10-01", "inputs": {"sigma": SIGMA, "delta": DELTA, "mu": MU, "tick": TICK},
           "windows": [one_window(raw, DAY0, DAY0 + 20 * 60_000_000, prem, st),
                       one_window(raw, DAY0 + 810 * 60_000_000, DAY0 + 830 * 60_000_000, prem, st)]}
    if not a.skip_day:
        res["whole_day"] = whole_day(raw, prem)
    top = ROOT.parent
    c = subprocess.run(["git", "-C", str(top), "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
    d = subprocess.run(["git", "-C", str(top), "status", "--porcelain", "--", str(HERE)], capture_output=True,
                       text=True)
    res["provenance"] = {"code_commit": c.stdout.strip() + ("+changes" if d.stdout.strip() else ""),
                         "machine": "2 cores, 7 GB", "inputs": [{"file": f, "sha256": rows[f][1],
                                                                 "manifest": "data/MANIFEST.md"} for f in (L2, TR)]}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
