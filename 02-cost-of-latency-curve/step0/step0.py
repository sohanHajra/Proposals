"""Step 0. Measure r = sigma * sqrt(dt) / delta for every Binance USDT perpetual on one day.

Rules are in step0/SPEC.md. Data is the free Tardis book_ticker file for each symbol.

    python step0/step0.py UNIVERSE_FILE PART NPARTS      (STEP0_DAY=2026/10/01 for another day)

Writes one JSON per symbol into results/step0/<day>/symbols/. summarize.py builds the table.
"""
import datetime as dt
import json
import math
import os
import subprocess
import sys
import tempfile

import numpy as np
import pandas as pd

DAY = os.environ.get("STEP0_DAY", "2026/11/01")
DAY0_US = int(dt.datetime.strptime(DAY, "%Y/%m/%d").replace(tzinfo=dt.timezone.utc).timestamp()) * 1_000_000
DAY_US = 86400 * 1_000_000
DELAYS_MS = [1, 10, 50, 100, 250, 500]
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "results", "step0", DAY.replace("/", "-"), "symbols")


def measure(sym):
    dst = os.path.join(OUT, f"{sym}.json")
    if os.path.exists(dst):
        return
    url = f"https://datasets.tardis.dev/v1/binance-futures/book_ticker/{DAY}/{sym.upper()}.csv.gz"
    tmp = tempfile.NamedTemporaryFile(suffix=".gz", delete=False).name
    if subprocess.run(["curl", "-sfL", "--retry", "3", "-o", tmp, url]).returncode != 0:
        json.dump({"symbol": sym, "error": "download failed"}, open(dst, "w"))
        return

    n = 0
    tw_spread = tw_bps = tw_len = 0.0
    last = None  # (time, spread, spread in bps) of the previous row, carried across chunks
    bids = set()
    second_mid = {}
    times, mids = [], []
    try:
        for ch in pd.read_csv(tmp, usecols=["timestamp", "ask_price", "bid_price"],
                              dtype={"timestamp": "int64", "ask_price": "float64", "bid_price": "float64"},
                              chunksize=2_000_000):
            ch = ch[(ch.bid_price > 0) & (ch.ask_price > ch.bid_price)]
            ch = ch[(ch.timestamp >= DAY0_US) & (ch.timestamp < DAY0_US + DAY_US)]
            if ch.empty:
                continue
            t = ch.timestamp.to_numpy()
            a = ch.ask_price.to_numpy()
            b = ch.bid_price.to_numpy()
            spread = a - b
            mid = (a + b) / 2
            bps = spread / mid * 1e4
            n += len(t)
            # time weighted spread: each quote counts for as long as it stood
            if last is not None:
                gap = t[0] - last[0]
                tw_spread += last[1] * gap
                tw_bps += last[2] * gap
                tw_len += gap
            gaps = np.diff(t).astype(float)
            tw_spread += float(np.sum(spread[:-1] * gaps))
            tw_bps += float(np.sum(bps[:-1] * gaps))
            tw_len += float(gaps.sum())
            last = (t[-1], spread[-1], bps[-1])
            bids.update(np.unique(b).tolist())
            second_mid.update(pd.Series(mid).groupby((t - DAY0_US) // 1_000_000).last().to_dict())
            times.append(t)
            mids.append(mid)
    finally:
        os.unlink(tmp)

    if n < 2 or tw_len <= 0:
        json.dump({"symbol": sym, "n_updates": n, "error": "too few rows"}, open(dst, "w"))
        return

    delta = tw_spread / tw_len
    steps = np.diff(np.array(sorted(bids)))
    tick = float(steps[steps > 1e-12].min()) if len(steps) else float("nan")

    # last mid in each second, carried forward over quiet seconds
    grid = pd.Series(second_mid).reindex(np.arange(86400)).ffill().bfill().to_numpy()

    def daily_vol(every_s):
        g = grid[::every_s]
        return float(math.sqrt(np.sum(np.diff(g) ** 2)))

    sig_1m = daily_vol(60)
    sig_5m = daily_vol(300)
    res = {"symbol": sym, "n_updates": int(n), "delta": delta, "delta_bps": tw_bps / tw_len,
           "tick": tick, "delta_ticks": delta / tick if tick > 0 else None,
           "mid_mean": float(np.mean(grid)), "sigma_day_1m": sig_1m, "sigma_day_5m": sig_5m}
    for d in DELAYS_MS:
        scale = math.sqrt(d / 1000 / 86400)
        res[f"r_{d}ms"] = sig_1m * scale / delta
        res[f"r5_{d}ms"] = sig_5m * scale / delta

    # check: std of the mid change over each delay, starting once a second
    T = np.concatenate(times)
    M = np.concatenate(mids)
    starts = DAY0_US + np.arange(1, 86399) * 1_000_000

    def mid_at(x):
        i = np.searchsorted(T, x, side="right") - 1
        return M[np.clip(i, 0, len(M) - 1)]

    m0 = mid_at(starts)
    for d in DELAYS_MS:
        res[f"direct_r_{d}ms"] = float(np.std(mid_at(starts + d * 1000) - m0)) / delta
    json.dump(res, open(dst, "w"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    symbols = [x.strip() for x in open(sys.argv[1]) if x.strip()]
    part, nparts = int(sys.argv[2]), int(sys.argv[3])
    for i, sym in enumerate(symbols):
        if i % nparts == part:
            try:
                measure(sym)
            except Exception as e:
                json.dump({"symbol": sym, "error": repr(e)}, open(os.path.join(OUT, f"{sym}.json"), "w"))
