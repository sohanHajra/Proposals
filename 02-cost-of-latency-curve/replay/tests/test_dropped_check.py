import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import dropped_check as D  # noqa: E402
import fast_engine as F  # noqa: E402


def run(rows, lo=50, size=100):
    ts, snap, side, px, q = (np.array(c) for c in zip(*rows))
    bid, ask = np.zeros(size), np.zeros(size)
    g = np.zeros(F.N_G, np.int64)
    g[[F.G_CUR, F.G_BB, F.G_BA, F.G_HI]] = -1
    g[F.G_LO] = size
    st = np.zeros(D.N_S, np.int64)
    best = np.array([np.inf])
    left = D.scan(ts.astype(np.int64), snap.astype(bool), side.astype(np.int8), px.astype(np.int64),
                  q.astype(float), bid, ask, lo, g, st, best, np.zeros(len(rows) + 1, np.int64), 0)
    return st, best[0], left


def test_far_drops_pass_and_the_distance_is_from_the_nearer_side():
    st, best, left = run([(1, True, 0, 100, 1.0), (1, True, 1, 101, 1.0), (2, False, 1, 160, 1.0),
                          (3, False, 0, 45, 1.0)])
    assert left == 0 and st[0] == 2 and st[2] == 0 and st[1] == 0
    assert best == (100 - 45) / 100


def test_a_drop_near_the_touch_fails():
    st, best, _ = run([(1, True, 0, 148, 1.0), (1, True, 1, 149, 1.0), (2, False, 1, 160, 1.0)])
    assert st[2] == 1 and best == 11 / 149


def test_touch_is_read_after_the_whole_timestamp():
    # the drop comes before the touch it is judged against, in the same timestamp
    st, best, _ = run([(1, True, 1, 160, 1.0), (1, True, 0, 100, 1.0), (1, True, 1, 101, 1.0)])
    assert st[1] == 0 and best == 59 / 101


def test_no_touch_is_counted():
    st, _, _ = run([(1, True, 1, 160, 1.0)])
    assert st[1] == 1
