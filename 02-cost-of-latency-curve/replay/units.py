"""The unit for every drawn symbol on one build day, fixed before any replay: the smallest order Binance
accepts, the larger of minQty and the minimum notional over the 00:00 UTC mid, rounded up to stepSize.

    python units.py DAY --raw DIR --info exchangeInfo.json --out results/replay

The mid is the touch of the level 2 file's opening snapshot. Refuses to write over a units file that exists.
"""

import argparse
import json
import subprocess
import sys
from decimal import ROUND_CEILING, Decimal
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_inputs  # noqa: E402
import tardis  # noqa: E402

ROOT = HERE.parent
MANIFEST = ROOT / "data" / "MANIFEST.md"
DRAW = ROOT / "results" / "symbols" / "crypto_draw.json"


def filters(c):
    f = {x["filterType"]: x for x in c["filters"]}
    return Decimal(f["LOT_SIZE"]["minQty"]), Decimal(f["LOT_SIZE"]["stepSize"]), Decimal(f["MIN_NOTIONAL"]["notional"])


def unit(mid, min_qty, step, notional):
    """(unit, True when the notional floor sets it). Decimal in, so the step rounding is exact."""
    by_notional = Decimal(notional) / Decimal(repr(float(mid)))
    x = max(Decimal(min_qty), by_notional)
    q = (x / Decimal(step)).to_integral_value(rounding=ROUND_CEILING) * Decimal(step)
    return q, by_notional > Decimal(min_qty)


def opening_touch(path, tick):
    """Timestamp, best bid and best ask (tick indices) of the file's first timestamp."""
    df = next(pd.read_csv(path, usecols=tardis.L2_COLS, chunksize=500_000,
                          dtype={"local_timestamp": np.int64, "side": "category", "price": np.float64,
                                 "amount": np.float64}, true_values=["true"], false_values=["false"]))
    t0 = int(df["local_timestamp"].iloc[0])
    d = df[(df["local_timestamp"] == t0) & (df["amount"] > 0)]
    if not d["is_snapshot"].all():
        raise ValueError("first timestamp is not a snapshot")
    pidx, _ = tardis.ticks(d["price"].to_numpy(), tick)
    ask = (d["side"] == "ask").to_numpy()
    if len(d) == len(df):
        raise ValueError("opening snapshot fills the whole first chunk")
    return t0, int(pidx[~ask].max()), int(pidx[ask].min())


def main():
    p = argparse.ArgumentParser()
    p.add_argument("day", choices=build_inputs.BUILD_DAYS)
    p.add_argument("--raw", required=True)
    p.add_argument("--info", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--symbols", nargs="*", help="other symbols instead of the draw, for timing")
    a = p.parse_args()
    out = Path(a.out) / f"units_{a.day}.json"
    if out.exists():
        sys.exit(f"{out} exists; not writing over it")
    info_raw = Path(a.info).read_bytes()
    meta = {c["symbol"]: c for c in json.loads(info_raw)["symbols"]}
    rows = tardis.manifest_rows(tardis.committed_manifest(MANIFEST))
    syms = a.symbols or [s["symbol"] for g in json.loads(DRAW.read_text())["groups"] for s in g["drawn"]]
    res, inputs = {}, []
    for s in syms:
        name = tardis.file_name("incremental_book_L2", a.day, s)
        f = Path(a.raw) / name
        size, h = f.stat().st_size, tardis.sha256(f)
        if rows.get(name) != (size, h):
            sys.exit(f"{name} has no matching manifest row at HEAD")
        inputs.append({"file": name, "sha256": h, "manifest": "data/MANIFEST.md"})
        c = meta[s]
        tick = float(next(x["tickSize"] for x in c["filters"] if x["filterType"] == "PRICE_FILTER"))
        t0, bb, ba = opening_touch(f, tick)
        mid = (bb + ba) / 2 * tick
        mq, st, nt = filters(c)
        q, binds = unit(mid, mq, st, nt)
        res[s] = {"mid": mid, "mid_ts_us": t0, "best_bid_ticks": bb, "best_ask_ticks": ba, "tick": tick,
                  "min_qty": str(mq), "step": str(st), "min_notional": str(nt), "unit": str(q),
                  "unit_notional": float(q) * mid, "notional_binds": bool(binds)}
        print(s, res[s]["unit"], binds, flush=True)
    top = ROOT.parent
    c = subprocess.run(["git", "-C", str(top), "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
    d = subprocess.run(["git", "-C", str(top), "status", "--porcelain", "--", str(HERE)], capture_output=True,
                       text=True)
    body = {"day": a.day, "symbols": len(res), "notional_binds": sum(r["notional_binds"] for r in res.values()),
            "units": res,
            "provenance": {"code_commit": c.stdout.strip() + ("+changes" if d.stdout.strip() else ""),
                           "inputs": inputs + [{"file": Path(a.info).name,
                                                "sha256": tardis.hashlib.sha256(info_raw).hexdigest(),
                                                "manifest": "data/MANIFEST.md"}]}}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(body, indent=1))
    print(json.dumps({k: body[k] for k in ("day", "symbols", "notional_binds")}))


if __name__ == "__main__":
    main()
