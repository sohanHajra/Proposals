"""Exploratory, written 2026-12-03 after release. Nothing here feeds the verdict.

c1_unfilled (specs written in LAB_NOTEBOOK.md on 2026-12-03 at 15:44 CST, before it ran)
  When the ticker touch and the five snapshot levels worse than it can't fill the order, 01's walk
  (s2f.taker_followups.walk_px) prices the rest at the last level used and adds nothing for the
  depth the order would have eaten. This measures how much of C1 rests on that.
    baseline     the walk as it is. Must give the stored C1 slope and dS(500 ms) exactly
    full_fills   only the decisions that five levels fill in full at every delay
    one_tick     the unfilled rest priced one tick beyond the last level used
    five_width   the unfilled rest priced beyond the last level used by the width of the snapshot's own
                 five levels on the side being taken at arrival (fifth level minus first). One tick if
                 there is no snapshot yet
    split        under the baseline, the change from 1 to 500 ms in the cost of the unfilled rest and
                 in the cost of what was filled. The two add up to dS(500 ms)
  It also counts, for the signal and random decisions, how often a book index or snapshot index
  is below zero (no book yet) at decision time and at each arrival, under both tie rules, and how
  many top of book and five level rows are crossed or locked.

The CryptoStruct days run through python -m s2fb.run cryptostruct BTCUSDT DAY explore c1_unfilled.
The Tardis days, which 01.b doesn't list apart from the build day, run through
python -m s2fb.explore_unfilled DAY with 01's own loader. Each day once.
"""
import glob
import json
import sys
import time

import numpy as np

from .paths import RESULTS, REPO
from s2f.replay import book_index_at
from s2f.taker import DELAYS_MS, slope_blocks, mean_ci, make_decisions
from s2f.taker_followups import walk_px, taker_arrays, mid_vec

J1, J500 = 0, len(DELAYS_MS) - 1
TICK = 0.1
C1_MIN_MEAN_500 = 0.1
SPECS = ("baseline", "full_fills", "one_tick", "five_width")
OUT = RESULTS / "exploratory" / "c1_unfilled"
SUMMARY = RESULTS / "exploratory" / "unfilled_remainder.json"


def walk_parts(book, S, ta, side, qty, tie_after=True):
    """The same walk as s2f.taker_followups.walk_px, step for step, but it also returns the unfilled
    rest, the last level used, the width of the five snapshot levels and whether a snapshot was seen."""
    k = np.maximum(book_index_at(book, ta, tie_after), 0)
    px0 = np.where(side > 0, book.ask_px[k], book.bid_px[k])
    q0 = np.where(side > 0, book.ask_qty[k], book.bid_qty[k]).astype(float)
    take = np.minimum(qty, q0)
    rem = qty - take
    notional = take * px0
    last = px0.copy()
    width = np.full(len(ta), np.nan)
    snap_ok = np.zeros(len(ta), bool)
    for sd in (1, -1):
        sel = np.where(side == sd)[0]
        if len(sel) == 0:
            continue
        opp = S[-sd]
        ks = np.searchsorted(opp["snap_ts"], ta[sel], "right" if tie_after else "left") - 1
        ok = ks >= 0
        snap_ok[sel] = ok
        lv_px = opp["snap_px"][np.maximum(ks, 0)] * (-sd)
        lv_q = opp["snap_q"][np.maximum(ks, 0)]
        width[sel] = np.where(ok, np.abs(lv_px[:, 4] - lv_px[:, 0]), np.nan)
        for L in range(5):
            p = lv_px[:, L]; q = lv_q[:, L]
            worse = (p > px0[sel]) if sd > 0 else (p < px0[sel])
            use = ok & worse & (rem[sel] > 1e-12)
            f = np.where(use, np.minimum(rem[sel], q), 0.0)
            notional[sel] += f * p
            rem[sel] -= f
            last[sel] = np.where(f > 0, p, last[sel])
    flag = rem > 1e-12
    rem_out = np.where(flag, rem, 0.0)
    return notional, rem_out, last, width, snap_ok, flag


def arrays(book, S, t, side, qty):
    n, nd = len(t), len(DELAYS_MS)
    mid0 = mid_vec(book, t, True)
    out = {s: np.zeros((n, nd)) for s in ("baseline", "one_tick", "five_width", "rem_part")}
    flag = np.zeros((n, nd), bool); no_snap = np.zeros((n, nd), bool)
    width_used = []
    for j, dms in enumerate(DELAYS_MS):
        ta = t + int(dms) * 1000
        notional, rem, last, width, snap_ok, fl = walk_parts(book, S, ta, side, qty)
        base_px = (notional + rem * last) / qty
        w = np.where(np.isfinite(width) & (width > 0), width, TICK)
        tick_px = (notional + rem * (last + side * TICK)) / qty
        width_px = (notional + rem * (last + side * w)) / qty
        for name, px in (("baseline", base_px), ("one_tick", tick_px), ("five_width", width_px)):
            out[name][:, j] = side * (px - mid0) / mid0 * 1e4
        out["rem_part"][:, j] = side * rem * (last - mid0) / (qty * mid0) * 1e4
        flag[:, j] = fl
        no_snap[:, j] = ~snap_ok
        if fl.any():
            width_used.append(w[fl])
    return out, flag, no_snap, mid0, (np.concatenate(width_used) if width_used else np.zeros(0))


def line(S, t):
    dS = S - S[:, [0]]
    b, ci = slope_blocks(dS, t)
    m, mci = mean_ci(dS[:, J500], t)
    return dict(slope_bps_per_logms=dict(est=b, ci95=ci), mean_dS_500ms=dict(mean=m, ci95=mci),
                day_rules=dict(slope_interval_above_zero=bool(ci[0] > 0), slope_interval_below_zero=bool(ci[1] < 0),
                               mean_dS_500ms_at_least_0_1=bool(m >= C1_MIN_MEAN_500)))


def no_book_counts(book, S, t):
    """How often an index is below zero (nothing seen yet), so that the clamp to row 0 or the
    negative index in passive.run would act. Decision time and every arrival, both tie rules."""
    out = {}
    for tie in (True, False):
        nm = "tie_after" if tie else "tie_before"
        k0 = book_index_at(book, t, tie)
        o = dict(decision_time=int((k0 < 0).sum()))
        o["arrival"] = int(sum((book_index_at(book, t + int(d) * 1000, tie) < 0).sum() for d in DELAYS_MS))
        o["snapshot_at_arrival"] = int(sum(
            (np.searchsorted(S[sd]["snap_ts"], t + int(d) * 1000, "right" if tie else "left") - 1 < 0).sum()
            for d in DELAYS_MS for sd in (1, -1)))
        out[nm] = o
    out["first_decision_minus_first_row_s"] = float((t.min() - book.ts[0]) / 1e6) if len(t) else None
    out["first_snapshot_minus_first_row_s"] = float((min(S[1]["snap_ts"][0], S[-1]["snap_ts"][0]) - book.ts[0]) / 1e6)
    return out


def crossed_counts(book, S):
    sp = np.round((book.ask_px - book.bid_px) / TICK)
    bid0 = S[1]["snap_px"][:, 0]             # buy like sign is +1 for bids
    ask0 = -S[-1]["snap_px"][:, 0]
    ss = np.round((ask0 - bid0) / TICK)
    return dict(top_of_book_rows=int(len(sp)), top_of_book_crossed=int((sp < 0).sum()), top_of_book_locked=int((sp == 0).sum()),
                five_level_rows=int(len(ss)), five_level_crossed=int((ss < 0).sum()), five_level_locked=int((ss == 0).sum()))


def c1_unfilled(prepped, t, side, qty, random_t=None):
    book, tr, S = prepped
    A, flag, no_snap, mid0, wused = arrays(book, S, t, side, qty)
    res = dict(n_decisions=int(len(t)), order_size=qty, tick=TICK)
    # baseline must match 01's own walk exactly
    a = taker_arrays(book, S, t, side, True, qty)
    res["baseline_matches_walk_px"] = bool(np.array_equal(a["S_walk"], A["baseline"]) and np.array_equal(a["flag_walk"], flag))
    res["flag_share_by_delay_ms"] = {int(d): float(flag[:, j].mean()) for j, d in enumerate(DELAYS_MS)}
    res["no_snapshot_share_by_delay_ms"] = {int(d): float(no_snap[:, j].mean()) for j, d in enumerate(DELAYS_MS)}
    res["five_width_used_bps_of_price_quantiles"] = (
        {str(q): float(np.quantile(wused / np.median(mid0) * 1e4, q)) for q in (0.1, 0.5, 0.9)} if len(wused) else None)
    res["five_width_used_usdt_quantiles"] = (
        {str(q): float(np.quantile(wused, q)) for q in (0.1, 0.5, 0.9)} if len(wused) else None)
    specs = {}
    for s in ("baseline", "one_tick", "five_width"):
        specs[s] = line(A[s], t)
        specs[s]["mean_S_by_delay_ms"] = {int(d): float(A[s][:, j].mean()) for j, d in enumerate(DELAYS_MS)}
    keep = ~flag.any(1)
    specs["full_fills"] = line(A["baseline"][keep], t[keep]) if keep.sum() > 1 else None
    if specs["full_fills"] is not None:
        specs["full_fills"]["n_decisions"] = int(keep.sum())
        specs["full_fills"]["share_kept"] = float(keep.mean())
    res["specs"] = specs
    rp = A["rem_part"]
    fp = A["baseline"] - rp
    tot = float((A["baseline"][:, J500] - A["baseline"][:, J1]).mean())
    rch = float((rp[:, J500] - rp[:, J1]).mean())
    fch = float((fp[:, J500] - fp[:, J1]).mean())
    res["split_dS_500ms"] = dict(total=tot, unfilled_part=rch, filled_part=fch,
                                 unfilled_share=(rch / tot) if tot != 0 else None,
                                 unfilled_part_mean_by_delay_ms={int(d): float(rp[:, j].mean()) for j, d in enumerate(DELAYS_MS)})
    res["no_book_signal"] = no_book_counts(book, S, t)
    if random_t is not None:
        res["no_book_random"] = no_book_counts(book, S, random_t)
    res["crossed"] = crossed_counts(book, S)
    return res


def run_tardis(day):
    """Tardis days through 01's own loader. 01's signal decisions at the frozen threshold."""
    from s2f.passive import prep_day
    from s2f.taker_followups import signal_decisions
    out = OUT / f"tardis_BTCUSDT_{day}.json"
    if out.exists():
        print("Refusing:", out, "exists, not overwriting it", file=sys.stderr)
        return 1
    t0 = time.time()
    prepped = prep_day(day)
    ts, ss, ngs, thr = signal_decisions(prepped[0])
    tr_, sr_, _ = make_decisions(prepped[0])
    res = c1_unfilled(prepped, ts, ss, 0.01, tr_)
    res.update(step="c1_unfilled", source="tardis", symbol="BTCUSDT", day=day, threshold_abs_imbalance=thr,
               role={"2026-09-01": "01 dev and 01.b build", "2026-10-01": "01 test", "2026-11-01": "01 test"}.get(day, "01 breadth"),
               seconds=round(time.time() - t0, 1))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1, default=float))
    print("wrote", out, flush=True)
    return 0


def tally():
    """The summary over the days that ran. Ranges and day counts by spec, test days and the rest apart."""
    rows = [json.load(open(f)) for f in sorted(glob.glob(str(OUT / "*.json")))]
    test = [r for r in rows if r["role"] == "test"]
    other = [r for r in rows if r["role"] != "test"]

    def stored(r):
        if r["source"] == "cryptostruct":
            d = REPO / "01b-signal-cost-confirm" / "results" / ("test" if r["role"] == "test" else "build") / f"cryptostruct_BTCUSDT_{r['day']}" / "c1.json"
            w = json.load(open(d))["C1"]["walk"]
            return w["slope_bps_per_logms"]["est"], w["mean_dS_500ms"]["mean"]
        stem = "followups_dev_" if r["day"] == "2026-09-01" else "followups_"
        d = REPO / "01-signal-to-fill" / "results" / "taker" / f"{stem}{r['day']}.json"
        w = json.load(open(d))["signal"]["H1_five_level_walk"]
        return w["slope_bps_per_logms"]["est"], w["mean_dS_500ms"]["mean"]

    def block(rs):
        o = dict(days=[r["day"] for r in rs], n_days=len(rs),
                 baseline_matches_walk_px_all=all(r["baseline_matches_walk_px"] for r in rs),
                 baseline_matches_stored_all=all(abs(stored(r)[0] - r["specs"]["baseline"]["slope_bps_per_logms"]["est"]) < 1e-12
                                                 and abs(stored(r)[1] - r["specs"]["baseline"]["mean_dS_500ms"]["mean"]) < 1e-12 for r in rs),
                 flag_pct_1ms=[100 * min(r["flag_share_by_delay_ms"]["1"] for r in rs), 100 * max(r["flag_share_by_delay_ms"]["1"] for r in rs)],
                 flag_pct_500ms=[100 * min(r["flag_share_by_delay_ms"]["500"] for r in rs), 100 * max(r["flag_share_by_delay_ms"]["500"] for r in rs)])
        base_s = np.array([r["specs"]["baseline"]["slope_bps_per_logms"]["est"] for r in rs])
        base_m = np.array([r["specs"]["baseline"]["mean_dS_500ms"]["mean"] for r in rs])
        for s in SPECS:
            sp = [r["specs"][s] for r in rs]
            sl = np.array([x["slope_bps_per_logms"]["est"] for x in sp])
            m5 = np.array([x["mean_dS_500ms"]["mean"] for x in sp])
            above = sum(x["day_rules"]["slope_interval_above_zero"] for x in sp)
            below = sum(x["day_rules"]["slope_interval_below_zero"] for x in sp)
            big = sum(x["day_rules"]["mean_dS_500ms_at_least_0_1"] for x in sp)
            so = dict(slope=[float(sl.min()), float(sl.max())], slope_median=float(np.median(sl)),
                      dS500=[float(m5.min()), float(m5.max())], dS500_median=float(np.median(m5)),
                      slope_ci_low_min=float(min(x["slope_bps_per_logms"]["ci95"][0] for x in sp)),
                      days_slope_above=int(above), days_slope_below=int(below), days_dS500_at_least_0_1=int(big),
                      passes_c1_rule=bool(above >= 10 and below == 0 and big >= 10) if len(rs) == 12 else None,
                      slope_change_pct=[float(100 * (sl / base_s - 1).min()), float(100 * (sl / base_s - 1).max())],
                      slope_median_change_pct=float(100 * (np.median(sl) / np.median(base_s) - 1)),
                      dS500_change_pct=[float(100 * (m5 / base_m - 1).min()), float(100 * (m5 / base_m - 1).max())],
                      dS500_median_change_pct=float(100 * (np.median(m5) / np.median(base_m) - 1)))
            if s == "full_fills":
                kept = [x["share_kept"] for x in sp]
                so["pct_kept"] = [100 * min(kept), 100 * max(kept)]
            o[s] = so
        sh = [r["split_dS_500ms"]["unfilled_share"] for r in rs]
        up = [r["split_dS_500ms"]["unfilled_part"] for r in rs]
        o["split"] = dict(unfilled_part=[min(up), max(up)], unfilled_pct_of_dS500=[100 * min(sh), 100 * max(sh)])
        return o

    def material(o):
        if o["n_days"] != 12:
            return None
        return bool(any(not o[s]["passes_c1_rule"] or o[s]["slope_median_change_pct"] < -25 or o[s]["dS500_median_change_pct"] < -25
                        for s in ("one_tick", "five_width")))

    nb = {}
    for r in rows:
        for k in ("no_book_signal", "no_book_random"):
            if k in r:
                for tie, v in r[k].items():
                    if isinstance(v, dict):
                        nb.setdefault(k, 0)
                        nb[k] += v["decision_time"] + v["arrival"] + v["snapshot_at_arrival"]
    cr = dict(top_of_book_crossed_or_locked=sum(r["crossed"]["top_of_book_crossed"] + r["crossed"]["top_of_book_locked"] for r in rows),
              five_level_crossed_or_locked=sum(r["crossed"]["five_level_crossed"] + r["crossed"]["five_level_locked"] for r in rows),
              top_of_book_rows=sum(r["crossed"]["top_of_book_rows"] for r in rows),
              five_level_rows=sum(r["crossed"]["five_level_rows"] for r in rows))
    out = dict(exploratory=True, date="2026-12-03", note="exploratory reanalysis of days already opened; specs in LAB_NOTEBOOK.md 2026-12-03",
               test_days=block(test), other_days={r["source"] + " " + r["day"]: dict(
                   role=r["role"], **{s: dict(slope=r["specs"][s]["slope_bps_per_logms"]["est"],
                                              ci95=r["specs"][s]["slope_bps_per_logms"]["ci95"],
                                              dS500=r["specs"][s]["mean_dS_500ms"]["mean"]) for s in SPECS},
                   flag_pct_1ms=100 * r["flag_share_by_delay_ms"]["1"], flag_pct_500ms=100 * r["flag_share_by_delay_ms"]["500"],
                   unfilled_pct_of_dS500=100 * r["split_dS_500ms"]["unfilled_share"],
                   baseline_matches_walk_px=r["baseline_matches_walk_px"]) for r in other},
               no_book_index_cells_all_days=nb, crossed_all_days=cr, days_run=len(rows))
    out["test_days"]["material_change"] = material(out["test_days"])
    SUMMARY.write_text(json.dumps(out, indent=1))
    print(json.dumps(out["test_days"], indent=1))
    return out


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "tally":
        tally()
        sys.exit(0)
    if len(sys.argv) != 2:
        print(__doc__); sys.exit(2)
    from s2f.paths import guard_day
    day = sys.argv[1]
    guard_day(day)                 # a day other than 2026-09-01 needs S2F_ALLOW_TEST_DAY=1, set on purpose
    sys.exit(run_tardis(day))
