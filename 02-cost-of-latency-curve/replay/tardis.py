"""Tardis binance-futures files read in chunks, one symbol day at a time, and a list of symbols on one
day streamed one symbol after another once each file has a manifest row.

Rows are taken in file order, which Tardis sorts by local_timestamp, and local_timestamp is the clock used.
"""

import datetime as dt
import hashlib
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

L2_COLS = ["local_timestamp", "is_snapshot", "side", "price", "amount"]
CHUNK = 2_000_000


def l2_chunks(path, chunk=CHUNK):
    for df in pd.read_csv(path, usecols=L2_COLS, chunksize=chunk,
                          dtype={"local_timestamp": np.int64, "side": "category", "price": np.float64,
                                 "amount": np.float64},
                          true_values=["true"], false_values=["false"]):
        yield (df["local_timestamp"].to_numpy(), df["is_snapshot"].to_numpy(dtype=bool),
               (df["side"].to_numpy() == "ask").astype(np.int8), df["price"].to_numpy(),
               df["amount"].to_numpy())


def trades(path, exch=False):
    """local_timestamp, price, buy; with exch=True the exchange timestamp comes last. Rows are single
    fills (Binance trade stream), so one taker order can be several rows."""
    cols = ["local_timestamp", "side", "price", "amount"] + (["timestamp"] if exch else [])
    df = pd.read_csv(path, usecols=cols,
                     dtype={"local_timestamp": np.int64, "timestamp": np.int64, "side": "category",
                            "price": np.float64, "amount": np.float64})
    out = (df["local_timestamp"].to_numpy(), df["price"].to_numpy(), (df["side"].to_numpy() == "buy"))
    return out + (df["timestamp"].to_numpy(),) if exch else out


def ticks(price, tick):
    """Integer tick index and how many prices sit more than 1e-6 ticks off the grid."""
    x = price / tick
    idx = np.rint(x).astype(np.int64)
    return idx, int(np.count_nonzero(np.abs(x - idx) > 1e-6))


# ---- a list of symbols on one day, one symbol at a time ----

KINDS = ("incremental_book_L2", "trades")
HEADER = "| File | Source | Role | Landed | Size (bytes) | SHA256 |"


def file_name(kind, day, symbol):
    return f"binance-futures_{kind}_{day}_{symbol.upper()}.csv.gz"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def manifest_rows(text):
    """File name -> (size, sha256) from a manifest table. Struck rows don't count."""
    out = {}
    for ln in text.splitlines():
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if len(cells) != 6 or cells[0] in ("File", "") or set(cells[0]) <= set("-") or "~~" in ln:
            continue
        out[cells[0]] = (int(cells[4].replace(",", "")), cells[5])
    return out


def committed_manifest(manifest):
    m = Path(manifest).resolve()
    top = subprocess.run(["git", "-C", str(m.parent), "rev-parse", "--show-toplevel"], capture_output=True,
                         text=True, check=True).stdout.strip()
    r = subprocess.run(["git", "-C", top, "show", f"HEAD:{m.relative_to(top).as_posix()}"], capture_output=True,
                       text=True)
    return r.stdout if r.returncode == 0 else ""


def register(day, symbols, raw, manifest, role, source="Tardis free first of month CSV, datasets.tardis.dev",
             kinds=KINDS, landed=None):
    """Hash every file of the list that is on disk and add a manifest row for each one not listed yet.
    A listed file whose hash differs is an error. Returns the rows added and the files missing."""
    landed = landed or dt.date.today().isoformat()
    text = Path(manifest).read_text()
    have = manifest_rows(text)
    added, missing = [], []
    for s in symbols:
        for k in kinds:
            name = file_name(k, day, s)
            f = Path(raw) / name
            if not f.exists():
                missing.append(name)
                continue
            size, h = f.stat().st_size, sha256(f)
            if name in have:
                if have[name] != (size, h):
                    raise ValueError(f"{name} on disk differs from its manifest row")
                continue
            added.append(f"| {name} | {source} | {role} | {landed} | {size:,} | {h} |")
    if added:
        lines = text.splitlines()
        last = max(i for i, ln in enumerate(lines) if ln.startswith("|"))
        lines[last + 1:last + 1] = added
        Path(manifest).write_text("\n".join(lines) + "\n")
    return added, missing


def stream_day(day, symbols, raw, manifest, kinds=KINDS, committed=True, chunk=CHUNK):
    """Yield (symbol, files) one symbol at a time. files maps kind to the L2 chunk iterator or the trades
    arrays (with the exchange timestamp), or to None when the file isn't on disk. Every file read must have
    a manifest row with its size and hash, committed at HEAD unless committed=False."""
    if set(kinds) - set(KINDS):
        raise ValueError(f"only {KINDS}")
    rows = manifest_rows(committed_manifest(manifest) if committed else Path(manifest).read_text())
    for s in symbols:
        files = {}
        for k in kinds:
            name = file_name(k, day, s)
            f = Path(raw) / name
            if not f.exists():
                files[k] = None
                continue
            if rows.get(name) != (f.stat().st_size, sha256(f)):
                raise ValueError(f"{name} has no matching manifest row{' at HEAD' if committed else ''}")
            files[k] = l2_chunks(f, chunk) if k == "incremental_book_L2" else trades(f, exch=True)
        yield s.upper(), files
