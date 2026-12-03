"""Exploratory checks written 2026-12-03, on the 01 Tardis BTCUSDT days (dev, test and breadth).
Nothing here feeds a result. Two questions from a reread of the code.

crossed   how many top of book rows and five level snapshot rows have the best bid at or above the
          best ask. The replay has no guard against a crossed book, so this says whether it mattered.
no book   01 clamps a "no book yet" index of minus one to row 0 in mid_vec, walk_px and taker_arrays
          (s2f.taker_followups) and in taker.run, and passive.run and fixed_price.run read row minus one
          (the last row of the day) through their mid. This counts how often any of those would
          act, for the random and the signal decisions: at decision time, at each arrival under both
          tie rules, on the realised volatility grid over the 10 s before a decision (mid_vec), and
          for the five level snapshot at arrival on the side being walked (walk_px skips the levels).

python -m s2fb.explore_book_checks DAY   (S2F_ALLOW_TEST_DAY=1 for any day but 2026-09-01)
Writes results/exploratory/book_checks/tardis_BTCUSDT_DAY.json once.
"""
import json
import sys

import numpy as np

from .paths import RESULTS
from s2f.passive import prep_day, H_US
from s2f.replay import book_index_at
from s2f.taker import DELAYS_MS, make_decisions
from s2f.taker_followups import signal_decisions, RV_WINDOW_US, RV_STEP_US

TICK = 0.1


def counts(book, S, t, side):
    o = {}
    for tie in (True, False):
        nm = "tie_after" if tie else "tie_before"
        sd = "right" if tie else "left"
        arr = 0; snap = 0
        for d in DELAYS_MS:
            ta = t + int(d) * 1000
            arr += int((book_index_at(book, ta, tie) < 0).sum())
            for s in (1, -1):
                sel = side == s
                ks = np.searchsorted(S[-s]["snap_ts"], ta[sel], sd) - 1
                snap += int((ks < 0).sum())
        o[nm] = dict(decision_time=int((book_index_at(book, t, tie) < 0).sum()), arrival_cells=arr, snapshot_at_arrival_cells=snap,
                     decisions_with_a_snapshot_miss=int(sum(
                         ((np.searchsorted(S[-s]["snap_ts"], t[side == s] + 1000, sd) - 1) < 0).sum() for s in (1, -1))))
    grid = t[:, None] - RV_WINDOW_US + RV_STEP_US * np.arange(RV_WINDOW_US // RV_STEP_US + 1)[None, :]
    kg = book_index_at(book, grid.ravel(), True).reshape(grid.shape)
    o["rv_grid_points_before_first_row"] = int((kg < 0).sum())
    o["decisions_with_rv_grid_before_first_row"] = int((kg < 0).any(1).sum())
    o["horizon_10s_index_below_zero"] = int(sum((book_index_at(book, t + int(d) * 1000 + H_US, True) < 0).sum() for d in DELAYS_MS))
    o["n_decisions"] = int(len(t))
    o["first_decision_after_first_row_s"] = float((t.min() - book.ts[0]) / 1e6) if len(t) else None
    return o


def main(day):
    out = RESULTS / "exploratory" / "book_checks" / f"tardis_BTCUSDT_{day}.json"
    if out.exists():
        print("Refusing:", out, "exists", file=sys.stderr); return 1
    book, tr, S = prep_day(day)
    sp = np.round((book.ask_px - book.bid_px) / TICK)
    bid0 = S[1]["snap_px"][:, 0]; ask0 = -S[-1]["snap_px"][:, 0]
    ss = np.round((ask0 - bid0) / TICK)
    res = dict(day=day, source="tardis", symbol="BTCUSDT", exploratory=True, date="2026-12-03",
               crossed=dict(top_of_book_rows=int(len(sp)), top_of_book_crossed=int((sp < 0).sum()), top_of_book_locked=int((sp == 0).sum()),
                            five_level_rows=int(len(ss)), five_level_crossed=int((ss < 0).sum()), five_level_locked=int((ss == 0).sum())))
    t, side, _ = make_decisions(book)
    res["random"] = counts(book, S, t, side)
    ts, ss_, _, thr = signal_decisions(book)
    res["signal"] = counts(book, S, ts, ss_)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1))
    print("wrote", out)
    return 0


def tally():
    """One summary over the Tardis days here and the CryptoStruct days that ran c1_unfilled."""
    import glob
    tz = [json.load(open(f)) for f in sorted(glob.glob(str(RESULTS / "exploratory" / "book_checks" / "tardis_BTCUSDT_*.json")))]
    cs = [json.load(open(f)) for f in sorted(glob.glob(str(RESULTS / "exploratory" / "c1_unfilled" / "cryptostruct_BTCUSDT_*.json")))]
    sig = [r["signal"] for r in tz]
    out = dict(exploratory=True, date="2026-12-03",
               tardis_days=[r["day"] for r in tz], cryptostruct_days=[r["day"] for r in cs],
               n_days=len(tz) + len(cs),
               crossed_or_locked_top_of_book=sum(r["crossed"]["top_of_book_crossed"] + r["crossed"]["top_of_book_locked"] for r in tz + cs),
               crossed_or_locked_five_level=sum(r["crossed"]["five_level_crossed"] + r["crossed"]["five_level_locked"] for r in tz + cs),
               top_of_book_rows=sum(r["crossed"]["top_of_book_rows"] for r in tz + cs),
               five_level_rows=sum(r["crossed"]["five_level_rows"] for r in tz + cs),
               top_of_book_index_below_zero_cells=sum(x[k][f] for r in tz for x in (r["signal"], r["random"]) for k in ("tie_after", "tie_before")
                                                      for f in ("decision_time", "arrival_cells"))
                                                  + sum(x[k][f] for r in cs for x in (r["no_book_signal"], r["no_book_random"]) for k in ("tie_after", "tie_before")
                                                        for f in ("decision_time", "arrival")),
               horizon_index_below_zero=sum(x["horizon_10s_index_below_zero"] for r in tz for x in (r["signal"], r["random"])),
               random_first_decision_after_first_row_s=min(r["random"]["first_decision_after_first_row_s"] for r in tz),
               rv_grid_signal_decisions=[min(x["decisions_with_rv_grid_before_first_row"] for x in sig), max(x["decisions_with_rv_grid_before_first_row"] for x in sig)],
               rv_grid_signal_decisions_total=sum(x["decisions_with_rv_grid_before_first_row"] for x in sig),
               rv_grid_random_decisions_total=sum(r["random"]["decisions_with_rv_grid_before_first_row"] for r in tz),
               signal_decisions_tardis_total=sum(x["n_decisions"] for x in sig),
               snapshot_miss_tardis_days=[r["day"] for r in tz if r["signal"]["tie_after"]["snapshot_at_arrival_cells"] > 0],
               snapshot_miss_tardis_decisions=sum(r["signal"]["tie_after"]["decisions_with_a_snapshot_miss"] for r in tz),
               snapshot_miss_tardis_cells=sum(r["signal"]["tie_after"]["snapshot_at_arrival_cells"] for r in tz),
               snapshot_miss_tardis_cells_max=max(r["signal"]["tie_after"]["snapshot_at_arrival_cells"] for r in tz),
               # c1_unfilled counted each cell once per side, and both sides share one snapshot clock, so halve it
               snapshot_miss_cryptostruct_days=[r["day"] for r in cs if r["no_book_signal"]["tie_after"]["snapshot_at_arrival"] > 0],
               snapshot_miss_cryptostruct_cells=sum(r["no_book_signal"]["tie_after"]["snapshot_at_arrival"] for r in cs) // 2,
               snapshot_miss_random_cells=sum(r["random"]["tie_after"]["snapshot_at_arrival_cells"] for r in tz)
                                          + sum(r["no_book_random"]["tie_after"]["snapshot_at_arrival"] for r in cs))
    p = RESULTS / "exploratory" / "book_checks" / "summary.json"
    p.write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "tally":
        tally(); sys.exit(0)
    from s2f.paths import guard_day
    guard_day(sys.argv[1])
    sys.exit(main(sys.argv[1]))
