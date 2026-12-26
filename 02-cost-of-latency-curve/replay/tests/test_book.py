import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import book  # noqa: E402
import tardis  # noqa: E402


def run(rows, lo=0, size=100, trades=None, k_work=0):
    ts, snap, side, px, amt = (np.array(c) for c in zip(*rows))
    bk = book.Book(lo, size)
    if trades is None:
        tts, tpx, tbuy = np.zeros(0, np.int64), np.zeros(0), np.zeros(0, bool)
    else:
        tts, tpx, tbuy = (np.array(c) for c in zip(*trades))
        tts, tbuy = tts.astype(np.int64), tbuy.astype(bool)
    n = len(ts)
    out = [np.zeros(n, np.int64) for _ in range(3)]
    work = np.full(max(k_work, 1), np.inf)
    tp, m = book.apply(bk.bid, bk.ask, bk.lo, bk.s, ts.astype(np.int64), snap.astype(bool), side.astype(np.int8),
                       px.astype(np.int64), amt.astype(float), tts, tpx.astype(float), tbuy, 0, k_work, work, True,
                       *out, 0)
    return bk, tp, [o[:m] for o in out], work


SNAP = [(1, True, 0, 50, 1.0), (1, True, 0, 49, 2.0), (1, True, 1, 52, 1.0), (1, True, 1, 53, 3.0)]


def test_snapshot_gives_touch():
    bk, _, (ts, bb, ba), _ = run(SNAP)
    assert list(ts) == [1] and bb[0] == 50 and ba[0] == 52


def test_removing_best_falls_to_next_level():
    bk, _, (ts, bb, ba), _ = run(SNAP + [(2, False, 0, 50, 0.0), (3, False, 1, 52, 0.0), (4, False, 1, 51, 5.0)])
    assert list(bb) == [50, 49, 49, 49] and list(ba) == [52, 52, 53, 51]


def test_side_empties():
    bk, _, (ts, bb, ba), _ = run(SNAP + [(2, False, 0, 50, 0.0), (2, False, 0, 49, 0.0)])
    assert bb[-1] == -1 and ba[-1] == 52


def test_new_snapshot_resets():
    rows = SNAP + [(2, False, 0, 51, 1.0), (5, True, 0, 40, 1.0), (5, True, 1, 45, 1.0)]
    bk, _, (ts, bb, ba), _ = run(rows)
    assert bb[-1] == 40 and ba[-1] == 45 and bk.s[4] == 2
    assert bk.bid[50] == 0.0 and bk.bid[51] == 0.0


def test_out_of_range_is_counted_not_applied():
    bk, _, (ts, bb, ba), _ = run(SNAP + [(2, False, 1, 150, 1.0), (2, False, 0, -3, 1.0)], lo=0, size=100)
    assert bk.s[3] == 2 and bb[-1] == 50 and ba[-1] == 52


def test_lo_offset():
    rows = [(1, True, 0, 1050, 1.0), (1, True, 1, 1052, 1.0)]
    _, _, (ts, bb, ba), _ = run(rows, lo=1000, size=100)
    assert bb[0] == 1050 and ba[0] == 1052


def test_crossed_book_counted():
    bk, _, _, _ = run(SNAP + [(2, False, 0, 53, 1.0)])
    assert bk.s[5] == 1


def test_trades_merge_up_to_each_timestamp():
    trades = [(0, 52.0, True), (1, 52.0, False), (3, 53.0, True), (9, 60.0, True)]
    _, tp, _, _ = run(SNAP + [(2, False, 0, 50, 0.0), (3, False, 0, 48, 1.0)], trades=trades)
    assert tp == 3


def test_ticks_flags_off_grid_prices():
    idx, off = tardis.ticks(np.array([0.07615, 0.07617, 0.076155]), 1e-5)
    assert list(idx[:2]) == [7615, 7617] and off == 1
