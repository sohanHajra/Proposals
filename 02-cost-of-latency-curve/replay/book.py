"""Order book rebuilt from level updates, one symbol day at a time.

Prices are integer tick indices. Each side is a dense array over [lo, lo + size); levels outside are
counted and skipped, which is safe for the touch as long as the range is wide (5x and 1/5x the first price).
"""

import numpy as np
from numba import njit

BID, ASK = 0, 1


class Book:
    def __init__(self, lo, size):
        self.lo = int(lo)
        self.bid = np.zeros(size)
        self.ask = np.zeros(size)
        # best bid, best ask (array positions, -1 when empty), previous row was snapshot, dropped, resets, crossed
        self.s = np.array([-1, -1, 0, 0, 0, 0], dtype=np.int64)


@njit(cache=True)
def _clear(bid, ask):
    bid[:] = 0.0
    ask[:] = 0.0


@njit(cache=True)
def apply(bid, ask, lo, s, ts, snap, side, pidx, amt, trade_ts, trade_px, trade_buy, tp, k_work, work,
          keep, out_ts, out_bb, out_ba, out_n):
    """Applies one chunk of updates, with trades merged in by timestamp.

    tp is the next trade to merge (returned). With k_work > 0 every trade and every new timestamp touches
    k_work slots of work, which stands in for the per setting bookkeeping of a replay. With keep, the touch
    after each timestamp is written to out_* from out_n on (returned).
    """
    n = ts.shape[0]
    size = bid.shape[0]
    nt = trade_ts.shape[0]
    for i in range(n):
        while tp < nt and trade_ts[tp] <= ts[i]:
            if k_work > 0:
                px = trade_px[tp]
                for k in range(k_work):
                    if trade_buy[tp] and px >= work[k]:
                        work[k] = px + 1.0
            tp += 1
        if snap[i] and s[2] == 0:
            _clear(bid, ask)
            s[0] = -1
            s[1] = -1
            s[4] += 1
        s[2] = 1 if snap[i] else 0
        j = pidx[i] - lo
        if j < 0 or j >= size:
            s[3] += 1
        elif side[i] == 0:
            bid[j] = amt[i]
            if amt[i] > 0.0:
                if j > s[0]:
                    s[0] = j
            elif j == s[0]:
                b = j - 1
                while b >= 0 and bid[b] <= 0.0:
                    b -= 1
                s[0] = b
        else:
            ask[j] = amt[i]
            if amt[i] > 0.0:
                if s[1] < 0 or j < s[1]:
                    s[1] = j
            elif j == s[1]:
                a = j + 1
                while a < size and ask[a] <= 0.0:
                    a += 1
                s[1] = a if a < size else -1
        if i == n - 1 or ts[i + 1] != ts[i]:
            if s[0] >= 0 and s[1] >= 0 and s[0] >= s[1]:
                s[5] += 1
            if k_work > 0 and s[0] >= 0:
                bb = float(s[0])
                for k in range(k_work):
                    if work[k] < bb:
                        work[k] = bb
            if keep:
                out_ts[out_n] = ts[i]
                out_bb[out_n] = s[0] + lo
                out_ba[out_n] = (s[1] + lo) if s[1] >= 0 else -1
                out_n += 1
    return tp, out_n
