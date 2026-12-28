"""sigma, delta, mu and mid changes per window for one symbol on one build day.

    python build_inputs.py DAY SYMBOL --trades F (--ticker F | --l2 F) --tick X --out results/build_inputs/DAY_SYMBOL.json

The mid comes from book_ticker (exchange timestamp, as Step 0) or from the book rebuilt from
incremental_book_L2 (local timestamp). Refuses to write over a results file that exists.
"""

import argparse
import datetime as dt
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import book  # noqa: E402
import measures  # noqa: E402
import probe_l2  # noqa: E402
import tardis  # noqa: E402

BUILD_DAYS = ("2026-10-01", "2026-11-01")


def from_ticker(path):
    df = pd.read_csv(path, usecols=["timestamp", "ask_price", "bid_price"],
                     dtype={"timestamp": np.int64, "ask_price": np.float64, "bid_price": np.float64})
    df = df[(df.bid_price > 0) & (df.ask_price > df.bid_price)]
    return df.timestamp.to_numpy(), df.bid_price.to_numpy(), df.ask_price.to_numpy()


def from_l2(path, tick):
    return from_l2_chunks(tardis.l2_chunks(path), tick)[:3]


def from_l2_chunks(chunks, tick):
    """Touch after each timestamp, the count of prices off the tick grid, and the book's counts of levels
    dropped out of range, snapshot resets and crossed timestamps."""
    bk = None
    parts = []
    off = 0
    for ts, snap, side, price, amt in chunks:
        pidx, o = tardis.ticks(price, tick)
        off += o
        if bk is None:
            p0 = float(np.median(pidx))
            bk = book.Book(int(p0 / 5.0), int(5.0 * p0) - int(p0 / 5.0) + 1)
        out = [np.zeros(len(ts), np.int64) for _ in range(3)]
        z = np.zeros(0, np.int64)
        _, m = book.apply(bk.bid, bk.ask, bk.lo, bk.s, ts, snap, side, pidx, amt, z, np.zeros(0),
                          np.zeros(0, bool), 0, 0, np.zeros(1), True, *out, 0)
        parts.append([o[:m] for o in out])
    t, bb, ba = (np.concatenate(c) for c in zip(*parts))
    ok = (bb > 0) & (ba > bb)
    st = {"dropped": int(bk.s[3]), "resets": int(bk.s[4]), "crossed": int(bk.s[5])}
    return t[ok], bb[ok] * tick, ba[ok] * tick, off, st


def tw_spread(t, bid, ask, day0):
    keep = (t >= day0) & (t < day0 + measures.DAY_S * 1_000_000)
    t, sp = t[keep], (ask - bid)[keep]
    gaps = np.diff(t).astype(float)
    return float(np.sum(sp[:-1] * gaps) / gaps.sum())


def main():
    p = argparse.ArgumentParser()
    p.add_argument("day", choices=BUILD_DAYS)
    p.add_argument("symbol")
    p.add_argument("--trades", required=True)
    p.add_argument("--ticker")
    p.add_argument("--l2")
    p.add_argument("--tick", type=float, required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--manifest", action="append", default=[], help="file=manifest for inputs listed elsewhere")
    a = p.parse_args()
    out = Path(a.out)
    if out.exists():
        sys.exit(f"{out} exists; not writing over it")
    day0 = int(dt.datetime.strptime(a.day, "%Y-%m-%d").replace(tzinfo=dt.timezone.utc).timestamp()) * 1_000_000
    if a.ticker:
        t, bid, ask = from_ticker(a.ticker)
        src, mid_file = "book_ticker", a.ticker
    else:
        t, bid, ask = from_l2(a.l2, a.tick)
        src, mid_file = "incremental_book_L2", a.l2
    mid = (bid + ask) / 2
    tt, tpx, buy, tex = tardis.trades(a.trades, exch=True)
    sig = measures.sigma_per_sqrt_s(t, mid, day0)
    delta = tw_spread(t, bid, ask, day0)
    mu = measures.mu_buy_orders(tt, tex, buy, day0)
    res = {"day": a.day, "symbol": a.symbol, "mid_from": src, "tick": a.tick, "sigma_per_sqrt_s": sig,
           "sigma_day_1m": sig * math.sqrt(measures.DAY_S), "delta": delta,
           "mu_buy_per_s": mu, "mu_counts": "taker orders, fills with the same exchange timestamp and side merged",
           "mu_buy_rows_per_s": measures.mu_buy(tt, buy, day0),
           "orders_not_monotone": measures.runs_not_monotone(tex, buy, tpx),
           "by_delay": {}}
    ticks = measures.ticks_in_window(t, mid, day0, tick=a.tick)
    for d in measures.DELAYS_MS:
        x = mu * d / 1000
        res["by_delay"][str(d)] = {"r": sig * math.sqrt(d / 1000) / delta, "mu_dt": x,
                                   "mu_dt_above_ln2": x > math.log(2), "mu_dt_at_or_above_1": x >= 1,
                                   "mid_changes": ticks[d], "ksm_flag": ticks[d]["flag_mean_below_1"]}
    man = dict(m.split("=", 1) for m in a.manifest)
    top = HERE.parent.parent
    c = subprocess.run(["git", "-C", str(top), "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
    d = subprocess.run(["git", "-C", str(top), "status", "--porcelain", "--", str(HERE)], capture_output=True,
                       text=True)
    res["provenance"] = {"code_commit": c.stdout.strip() + ("+changes" if d.stdout.strip() else ""),
                         "inputs": [{"file": Path(f).name, "sha256": probe_l2.sha256(f),
                                     "manifest": man.get(Path(f).name, "data/MANIFEST.md")}
                                    for f in (mid_file, a.trades)]}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != "provenance"}))


if __name__ == "__main__":
    main()
