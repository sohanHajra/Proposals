"""The unit for every drawn symbol on one build day, fixed before any replay: the smallest order Binance
accepts, the larger of minQty and the minimum notional over the 00:00 UTC mid, rounded up to stepSize.

    python units.py DAY --raw DIR --info exchangeInfo.json --out results/replay

The mid is the touch after the level 2 file's first timestamp: the opening snapshot and any updates sharing
its timestamp. Refuses to write over a units file that exists.
"""

import argparse
import json
import subprocess
import sys
from decimal import ROUND_CEILING, Decimal
from pathlib import Path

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


def touch_after_first(ts, snap, side, pidx, amt):
    """Timestamp, best bid and best ask (tick indices) of the book after every row of the first timestamp,
    which opens with the day's snapshot and can carry updates after it."""
    t0 = ts[0]
    if not snap[0]:
        raise ValueError("file does not open with a snapshot")
    book = ({}, {})
    for i in range(len(ts)):
        if ts[i] != t0:
            break
        b = book[int(side[i])]
        if amt[i] > 0:
            b[int(pidx[i])] = amt[i]
        else:
            b.pop(int(pidx[i]), None)
    else:
        raise ValueError("first timestamp fills the whole chunk")
    return int(t0), max(book[0]), min(book[1])


def opening_touch(path, tick):
    ts, snap, side, price, amt = next(tardis.l2_chunks(path, 500_000))
    pidx, _ = tardis.ticks(price, tick)
    return touch_after_first(ts, snap, side, pidx, amt)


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
