"""Exploratory, written 2026-12-03 after release. Nothing here feeds a verdict.

A possible double count in 01's passive queue walk (s2f.passive.walk). If the ticker row that shows
my level shrinking because of a trade is stamped before that trade, walk first treats the drop as a
cancel (split between ahead and behind by the cancel rule) and then the trade lowers the queue ahead
again. That would move me forward twice for one trade and favour fills.

What this does, on 2026-09-01 (Tardis BTCUSDT, the 01 dev day) only, with 01's random decisions, the
repricing passive order of 01's H2, the primary tie rule and the same seeds as 01:
  original   01's walk, copied step for step. It must give exactly what s2f.passive.walk gives
  corrected  the same walk, except that when a trade at my price arrives, any drop at my level that
             was treated as a cancel within the last W of exchange time, and since the last trade at
             my price, is first undone (up to the trade's size), so that drop and the trade count once.
             W is 1 ms, 10 ms and 100 ms, fixed before it ran.
It counts how often a trade at my price meets such a drop, and compares fill rates under front,
random and back. A drop that really was a cancel and happened to come just before a trade is also
undone, so the corrected walk leans the other way. The gap between the two is a range, not a fix.

python -m s2fb.explore_double_count [N]   (N limits the number of decisions, for a quick look)
"""
import json
import sys
import time

import numpy as np

from .paths import RESULTS
from s2f.passive import prep_day, walk as walk01, QTY, H_US, T_TRADE, T_TICK, RULES
from s2f.replay import book_index_at
from s2f.taker import DELAYS_MS, SEED, make_decisions, slope_blocks

WINDOWS_US = (1000, 10_000, 100_000)
OUT = RESULTS / "exploratory" / "passive_double_count" / "tardis_BTCUSDT_2026-09-01.json"


def walk_variants(p, ahead0, ev_kind, ev_ts, ev_a, ev_b, ev_snap_px, ev_snap_q, seed, qty=QTY):
    """Variant 0 is 01's walk. Variants 1.. are the corrected walk with each window in WINDOWS_US.
    Each variant gets its own rng with the same seed, so it draws the same numbers as 01 (a restore
    never draws)."""
    nv = 1 + len(WINDOWS_US)
    filled = np.zeros((nv, 3))
    hits = np.zeros((nv, 3), int)          # trades at my price that met an earlier drop in the window
    qty_undone = np.zeros((nv, 3))
    for v in range(nv):
        rng = np.random.default_rng(seed)
        W = None if v == 0 else WINDOWS_US[v - 1]
        A = np.array([ahead0] * 3, float); Bq = np.zeros(3); f = np.zeros(3)
        pend = [[], [], []]                 # per rule: [ts, c, a_cut, b_cut] of drops since the last trade at p
        best_above = False
        for e in range(len(ev_kind)):
            k = ev_kind[e]
            if k == T_TRADE:
                px, q = ev_a[e], ev_b[e]
                if px > p:
                    continue
                for r in range(3):
                    if f[r] >= qty:
                        continue
                    if px < p:
                        f[r] = qty; continue
                    # the check: a drop at my level within W before this trade, since the last trade at p
                    pr = [x for x in pend[r] if ev_ts[e] - x[0] <= (W if W is not None else -1)]
                    tot = sum(x[1] for x in pr)
                    if tot > 0 and W is not None:
                        m = min(q, tot); hits[v, r] += 1; qty_undone[v, r] += m
                        for x in reversed(pr):          # newest first
                            if m <= 0:
                                break
                            y = min(x[1], m); fr = y / x[1]
                            A[r] += x[2] * fr; Bq[r] += x[3] * fr
                            x[1] -= y; x[2] -= x[2] * fr; x[3] -= x[3] * fr; m -= y
                    elif W is None:
                        win = [x for x in pend[r] if ev_ts[e] - x[0] <= WINDOWS_US[-1]]
                        if sum(x[1] for x in win) > 0:
                            hits[v, r] += 1
                    pend[r] = []
                    take = min(A[r], q)
                    A[r] -= take
                    rest = q - take
                    if rest > 0:
                        f[r] += min(rest, qty - f[r])
                        if f[r] >= qty - 1e-12:
                            f[r] = qty
                if (f >= qty).all():
                    break
                continue
            if k == T_TICK:
                px, q = ev_a[e], ev_b[e]
                if px > p:
                    best_above = True
                    continue
                best_above = False
                qobs = q if px == p else 0.0
            else:
                if not best_above:
                    continue
                pxs = ev_snap_px[e]
                hit = np.where(pxs == p)[0]
                if len(hit) == 0:
                    if p < pxs.min():
                        break
                    qobs = 0.0
                else:
                    qobs = ev_snap_q[e][hit[0]]
            for r in range(3):
                if f[r] >= qty:
                    continue
                Q = A[r] + Bq[r]
                d = qobs - Q
                if d > 0:
                    Bq[r] += d
                elif d < 0:
                    c = min(-d, Q)
                    if r == 0:
                        a_cut = min(A[r], c)
                    elif r == 2:
                        a_cut = max(0.0, c - Bq[r])
                    else:
                        if c >= Q:
                            a_cut = A[r]
                        else:
                            x = rng.random() * (Q - c)
                            a_cut = max(0.0, min(A[r], x + c) - x)
                    b_cut = min(Bq[r], c - a_cut)
                    A[r] -= a_cut
                    Bq[r] = max(0.0, Bq[r] - (c - a_cut))
                    pend[r].append([ev_ts[e], c, a_cut, b_cut])
        filled[v] = f
    return filled, hits, qty_undone


def events(book, S, t, side, d_us, tie_after=True, h_us=H_US):
    """The same event list as s2f.passive.one."""
    s = S[side]
    ta = t + d_us
    k = book_index_at(book, ta, tie_after)
    if k < 0:
        return None
    my_px = (book.bid_px[k] if side > 0 else book.ask_px[k]) * side
    q0 = float(book.bid_qty[k] if side > 0 else book.ask_qty[k])
    tend = ta + h_us
    lo_side = "right" if tie_after else "left"
    lo_t = np.searchsorted(s["tr_ts"], ta, lo_side); hi_t = np.searchsorted(s["tr_ts"], tend, "right")
    lo_k = np.searchsorted(s["tick_ts"], ta, lo_side); hi_k = np.searchsorted(s["tick_ts"], tend, "right")
    lo_s = np.searchsorted(s["snap_ts"], ta, lo_side); hi_s = np.searchsorted(s["snap_ts"], tend, "right")
    nt, nk, ns = hi_t - lo_t, hi_k - lo_k, hi_s - lo_s
    ts = np.concatenate([s["tr_ts"][lo_t:hi_t], s["tick_ts"][lo_k:hi_k], s["snap_ts"][lo_s:hi_s]])
    kind = np.concatenate([np.zeros(nt, int), np.ones(nk, int), np.full(ns, 2)])
    a = np.concatenate([s["tr_px"][lo_t:hi_t], s["tick_px"][lo_k:hi_k], np.zeros(ns)])
    b = np.concatenate([s["tr_q"][lo_t:hi_t], s["tick_q"][lo_k:hi_k], np.zeros(ns)])
    spx = np.zeros((len(ts), 5)); sq = np.zeros((len(ts), 5))
    spx[nt + nk:] = s["snap_px"][lo_s:hi_s]; sq[nt + nk:] = s["snap_q"][lo_s:hi_s]
    o = np.lexsort((kind, ts))
    return my_px, q0, kind[o], ts[o], a[o], b[o], spx[o], sq[o]


def main(max_n=None):
    if OUT.exists() and max_n is None:
        print("Refusing:", OUT, "exists", file=sys.stderr); return 1
    t0 = time.time()
    book, tr, S = prep_day("2026-09-01")
    t, side, ngaps = make_decisions(book)
    if max_n:
        t, side = t[:max_n], side[:max_n]
    n, nd, nv = len(t), len(DELAYS_MS), 1 + len(WINDOWS_US)
    F = np.zeros((n, nd, nv, 3)); H = np.zeros((n, nd, nv, 3), int); U = np.zeros((n, nd, nv, 3))
    same01 = True
    valid = np.ones(n, bool)
    for i in range(n):
        for j, dms in enumerate(DELAYS_MS):
            ev = events(book, S, t[i], side[i], int(dms) * 1000)
            if ev is None:
                valid[i] = False; continue
            p, q0, kind, ts, a, b, spx, sq = ev
            fl, hits, und = walk_variants(p, q0, kind, ts, a, b, spx, sq, (SEED, i, j))
            ref, _, _ = walk01(p, q0, kind, a, b, spx, sq, np.random.default_rng((SEED, i, j)))
            if not np.array_equal(ref, fl[0]):
                same01 = False
            F[i, j] = fl; H[i, j] = hits; U[i, j] = und
    F, H, U, t = F[valid], H[valid], U[valid], t[valid]
    full = (F >= QTY - 1e-12).astype(float)
    names = ["original"] + [f"corrected_{w // 1000}ms" for w in WINDOWS_US]
    res = dict(step="passive_double_count", day="2026-09-01", source="tardis", exploratory=True, date="2026-12-03",
               n_decisions=int(len(t)), original_matches_01_walk=same01, windows_ms=[w // 1000 for w in WINDOWS_US])
    for q, rule in enumerate(RULES):
        o = {}
        for v, nm in enumerate(names):
            fp = full[:, :, v, q]
            beta, ci = slope_blocks(fp, t)
            o[nm] = dict(fill_prob_by_delay_ms={int(d): float(fp[:, j].mean()) for j, d in enumerate(DELAYS_MS)},
                         fill_prob_all_delays=float(fp.mean()),
                         H2_slope_fill_per_logms=dict(est=beta, ci95=ci))
            if v > 0:
                o[nm]["share_cells_with_a_hit"] = float((H[:, :, v, q] > 0).mean())
                o[nm]["hits_per_cell"] = float(H[:, :, v, q].mean())
                o[nm]["qty_undone_per_cell_btc"] = float(U[:, :, v, q].mean())
                o[nm]["fill_prob_change_pts_all_delays"] = float(100 * (fp.mean() - full[:, :, 0, q].mean()))
                o[nm]["fill_prob_change_pts_by_delay_ms"] = {int(d): float(100 * (fp[:, j].mean() - full[:, j, 0, q].mean())) for j, d in enumerate(DELAYS_MS)}
                o[nm]["cells_changed_share"] = float((full[:, :, v, q] != full[:, :, 0, q]).mean())
        o["original"]["share_cells_trade_meets_drop_within_100ms"] = float((H[:, :, 0, q] > 0).mean())
        res[rule] = o
    res["seconds"] = round(time.time() - t0, 1)
    if max_n:
        print(json.dumps(res, indent=1)); return 0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1))
    print("wrote", OUT)
    return 0


def tally():
    """Ranges for the write up, from the one day file."""
    d = json.loads(OUT.read_text())
    out = dict(exploratory=True, date="2026-12-03", day=d["day"], n_decisions=d["n_decisions"],
               original_matches_01_walk=d["original_matches_01_walk"])
    for w in d["windows_ms"]:
        k = f"corrected_{w}ms"
        out[k] = dict(share_cells_with_a_hit=[min(d[r][k]["share_cells_with_a_hit"] for r in RULES), max(d[r][k]["share_cells_with_a_hit"] for r in RULES)],
                      **{r: dict(max_abs_fill_change_pts=max(abs(v) for v in d[r][k]["fill_prob_change_pts_by_delay_ms"].values()),
                                 fill_change_pts_all_delays=d[r][k]["fill_prob_change_pts_all_delays"],
                                 cells_changed_pct=100 * d[r][k]["cells_changed_share"],
                                 h2_slope=d[r][k]["H2_slope_fill_per_logms"]["est"],
                                 h2_ci=d[r][k]["H2_slope_fill_per_logms"]["ci95"]) for r in RULES})
        out[k]["max_abs_fill_change_pts_any_rule"] = max(out[k][r]["max_abs_fill_change_pts"] for r in RULES)
        out[k]["max_cells_changed_pct_any_rule"] = max(out[k][r]["cells_changed_pct"] for r in RULES)
    out["original"] = {r: dict(h2_slope=d[r]["original"]["H2_slope_fill_per_logms"]["est"], h2_ci=d[r]["original"]["H2_slope_fill_per_logms"]["ci95"],
                               fill_prob_all_delays=d[r]["original"]["fill_prob_all_delays"]) for r in RULES}
    p = OUT.parent / "summary.json"
    p.write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "tally":
        tally(); sys.exit(0)
    sys.exit(main(int(sys.argv[1]) if len(sys.argv) > 1 else None))
