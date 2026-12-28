"""Which Step 0 eligible symbols are stock, ETF, commodity or other non crypto perpetuals, from Binance USD-M
contract metadata (fapi/v1/exchangeInfo), and how each listed tickSize compares with Step 0's tick.

    python non_crypto.py --info exchangeInfo.json --out-dir ../results/symbols

Writes non_crypto.json and non_crypto_excluded.txt (one symbol per line, for symbol_draw.py --exclude).
Stops without writing if any eligible symbol can't be put on one side cleanly.
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import symbol_draw as sd  # noqa: E402

NON_CRYPTO_TYPES = {"EQUITY", "HK_EQUITY", "KR_EQUITY", "TW_EQUITY", "CN_EQUITY", "COMMODITY", "FX", "PREMARKET"}
TRADFI_TAGS = {"TradFi", "Pre-IPO"}


def classify(c):
    if c is None:
        return "unclear"
    tags = set(c.get("underlyingSubType") or [])
    typ, ct = c.get("underlyingType"), c.get("contractType")
    if ct == "TRADIFI_PERPETUAL" or tags & TRADFI_TAGS or typ in NON_CRYPTO_TYPES:
        return "non_crypto"
    if ct == "PERPETUAL" and (typ == "COIN" or (typ == "INDEX" and "Crypto" in tags)):
        return "crypto"
    return "unclear"


def tick_size(c):
    return next(float(f["tickSize"]) for f in c["filters"] if f["filterType"] == "PRICE_FILTER")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--info", required=True)
    p.add_argument("--out-dir", required=True)
    a = p.parse_args()
    raw = Path(a.info).read_bytes()
    info = json.loads(raw)
    meta = {c["symbol"]: c for c in info["symbols"]}
    files = [HERE.parent / "results" / "step0" / d / "per_symbol.csv" for d in sd.BUILD_DAYS]
    tables = [sd.read_day(f) for f in files]
    elig = sorted(sd.eligible(tables))
    cls = {s: classify(meta.get(s)) for s in elig}
    unclear = [s for s in elig if cls[s] == "unclear"]
    if unclear:
        sys.exit(f"unclear: {unclear}")
    excl = [s for s in elig if cls[s] == "non_crypto"]
    ticks = []
    for s in elig:
        listed = tick_size(meta[s])
        step0 = [float(t[s]["tick"]) for t in tables]
        same = [bool(np.isclose(listed, x, rtol=1e-6)) for x in step0]
        if not all(same):
            ticks.append({"symbol": s, "listed": listed, "step0": dict(zip(sd.BUILD_DAYS, step0)),
                          "class": cls[s]})
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    res = {"info_file": Path(a.info).name, "info_sha256": hashlib.sha256(raw).hexdigest(),
           "info_server_time_ms": info.get("serverTime"), "contracts_listed": len(meta), "eligible": len(elig),
           "crypto": len(elig) - len(excl), "non_crypto": len(excl),
           "excluded": [{"symbol": s, "contractType": meta[s]["contractType"],
                         "underlyingType": meta[s]["underlyingType"],
                         "underlyingSubType": meta[s]["underlyingSubType"]} for s in excl],
           "kept_non_coin": [s for s in elig if cls[s] == "crypto" and meta[s]["underlyingType"] != "COIN"],
           "tick_mismatches": ticks,
           "tick_mismatches_crypto": sum(t["class"] == "crypto" for t in ticks),
           "provenance": {"code_commit": sd.code_commit(),
                          "inputs": [{"file": Path(a.info).name, "sha256": hashlib.sha256(raw).hexdigest()}]
                          + [{"file": str(f.relative_to(HERE.parent)), "sha256": sd.sha256(f)} for f in files]}}
    (out / "non_crypto.json").write_text(json.dumps(res, indent=1))
    (out / "non_crypto_excluded.txt").write_text("".join(s + "\n" for s in excl))
    print(res["eligible"], res["crypto"], res["non_crypto"], len(ticks), res["tick_mismatches_crypto"])


if __name__ == "__main__":
    main()
