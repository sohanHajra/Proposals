import numpy as np

from s2fc import paths  # noqa: F401
from s2f.replay import Book
from s2fc.rules import crossed_rows, data_start_keep
from s2fc.markout import gap_overlap


def make(bid=(100.0, 100.0, 100.1), ask=(100.1, 100.2, 100.2), snap_bid0=(100.0, 100.0), snap_ask0=(100.1, 100.1),
         ts=(1_000_000, 2_000_000, 3_000_000), snap_ts=(1_500_000, 2_500_000)):
    n = len(ts)
    book = Book(np.array(ts, np.int64), np.array(bid), np.ones(n, np.float32), np.array(ask), np.ones(n, np.float32))
    sb = np.array([[b - 0.1 * i for i in range(5)] for b in snap_bid0])
    sa = np.array([[a + 0.1 * i for i in range(5)] for a in snap_ask0])
    S = {1: dict(snap_ts=np.array(snap_ts, np.int64), snap_px=sb, snap_q=np.ones_like(sb)),
         -1: dict(snap_ts=np.array(snap_ts, np.int64), snap_px=-sa, snap_q=np.ones_like(sa))}
    return book, S


def test_clean_book_does_not_stop():
    r = crossed_rows(*make())
    assert not r["stop"] and r["top_of_book_crossed"] == 0 and r["five_level_locked"] == 0


def test_crossed_top_of_book_stops_and_logs_the_row():
    book, S = make(bid=(100.0, 100.3, 100.1))
    r = crossed_rows(book, S)
    assert r["stop"] and r["top_of_book_crossed"] == 1
    assert r["first_top_of_book_rows"][0]["ts"] == 2_000_000


def test_locked_five_level_row_stops():
    r = crossed_rows(*make(snap_ask0=(100.1, 100.0)))
    assert r["stop"] and r["five_level_locked"] == 1 and r["top_of_book_crossed"] == 0


def test_start_of_data_rule():
    book, S = make()
    t = np.array([1_000_000, 1_499_000, 1_499_001, 2_000_000], np.int64)
    # first arrival t + 1 ms must be strictly after the first snapshot at 1.5 s
    assert data_start_keep(book, S, t).tolist() == [False, False, True, True]
    assert data_start_keep(book, S, t, lookback_us=600_000).tolist() == [False, False, False, True]


def test_gap_overlap():
    book, _ = make(ts=(0, 1_000_000, 3_000_000, 4_000_000), bid=(1, 1, 1, 1), ask=(2, 2, 2, 2))
    lo = np.array([0, 1_500_000, 3_100_000, 3_500_000]); hi = lo + 400_000
    assert gap_overlap(book, lo, hi).tolist() == [False, True, False, False]
    assert gap_overlap(book, np.array([3_800_000]), np.array([4_100_000])).tolist() == [True]
