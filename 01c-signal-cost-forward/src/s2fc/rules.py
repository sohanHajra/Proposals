"""Two rules registered for 01.c before any test day (PREREGISTRATION.md, Depends on the unfilled
remainder check).

Crossed book guard. Neither 01 nor 01.b stops on a crossed book. On the 22 Binance BTCUSDT days
those two used there was no crossed or locked row, top of book or five level, but nothing would
have stopped one. Here a day with any top of book row where the best bid is at or above the best
ask, or any five level row where that holds for the first levels, stops the runner. The rows are
written to the day's book_check.json, the runner refuses every later unit of that day, and the
verdict counts it as left out for a crossed book, so a reserve takes its place. Nothing is skipped
without a record.

Start of data rule. 01's code clamps an index of minus one to row 0, and the five level walk
before the first snapshot prices the order on the ticker touch alone. A signal decision can fire
in the first second of a file. A decision is dropped, and counted, if its first arrival (t + 1 ms)
is not strictly after the first five level snapshot, or if any window it reads starts before the
first top of book row. In 01.c nothing reads before the decision time, so the window part only
checks t itself, but the function takes a look back for any later use.
"""
import numpy as np

TICK = 0.1
FIRST_ARRIVAL_US = 1000
MAX_ROWS_LOGGED = 50


def crossed_rows(book, S, tick=TICK):
    """Counts and the first rows where the book is crossed or locked, top of book and five level."""
    sp = np.round((book.ask_px - book.bid_px) / tick)
    bad_t = np.flatnonzero(sp <= 0)
    bid0 = S[1]["snap_px"][:, 0]               # bids are stored with sign +1
    ask0 = -S[-1]["snap_px"][:, 0]             # asks with sign -1
    ss = np.round((ask0 - bid0) / tick)
    bad_s = np.flatnonzero(ss <= 0)
    out = dict(top_of_book_rows=int(len(sp)), top_of_book_crossed=int((sp < 0).sum()),
               top_of_book_locked=int((sp == 0).sum()),
               five_level_rows=int(len(ss)), five_level_crossed=int((ss < 0).sum()),
               five_level_locked=int((ss == 0).sum()))
    out["first_top_of_book_rows"] = [dict(ts=int(book.ts[i]), bid=float(book.bid_px[i]), ask=float(book.ask_px[i]))
                                     for i in bad_t[:MAX_ROWS_LOGGED]]
    out["first_five_level_rows"] = [dict(ts=int(S[1]["snap_ts"][i]), bid=float(bid0[i]), ask=float(ask0[i]))
                                    for i in bad_s[:MAX_ROWS_LOGGED]]
    out["stop"] = bool(len(bad_t) or len(bad_s))
    return out


def data_start_keep(book, S, t, lookback_us=0):
    """Boolean mask of decisions kept by the start of data rule."""
    first_snap = min(S[1]["snap_ts"][0], S[-1]["snap_ts"][0]) if len(S[1]["snap_ts"]) else np.iinfo(np.int64).max
    keep = (t + FIRST_ARRIVAL_US > first_snap) & (t - lookback_us >= book.ts[0])
    return keep
