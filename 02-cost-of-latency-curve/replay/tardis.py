"""Tardis binance-futures files read in chunks, one symbol day at a time.

Rows are taken in file order, which Tardis sorts by local_timestamp, and local_timestamp is the clock used.
"""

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
