"""CryptoStruct day files (binance_swap-SYM-DAY.txt.zst) as the same level update chunks tardis.l2_chunks gives.

Only for sizing a heavy BTCUSDT day while the Tardis file can't be fetched. Types 0 (snapshot) and 1 (update)
are read, as in 01c's loader; times are adapterTs in microseconds. Trades are not read.
"""

import json
import subprocess

import numpy as np

CHUNK = 2_000_000


def l2_chunks(path, chunk=CHUNK):
    p = subprocess.Popen(["zstd", "-dc", str(path)], stdout=subprocess.PIPE, bufsize=1 << 24)
    ts, snap, side, price, amt = [], [], [], [], []
    try:
        first = True
        for ln in p.stdout:
            if first:
                first = False
                continue
            if ln[1:3] not in (b"0,", b"1,"):
                continue
            a = json.loads(ln)
            t = a[4] // 1000
            s = a[0] == 0
            for lv in a[6]:
                ts.append(t)
                snap.append(s)
                side.append(lv[0])
                price.append(float(lv[1]))
                amt.append(float(lv[2]))
            if len(ts) >= chunk:
                yield (np.array(ts, dtype=np.int64), np.array(snap, dtype=bool), np.array(side, dtype=np.int8),
                       np.array(price), np.array(amt))
                ts, snap, side, price, amt = [], [], [], [], []
        if ts:
            yield (np.array(ts, dtype=np.int64), np.array(snap, dtype=bool), np.array(side, dtype=np.int8),
                   np.array(price), np.array(amt))
    finally:
        p.stdout.close()
        p.wait()
