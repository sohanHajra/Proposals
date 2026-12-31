"""The ten checks of the 1 ms diagnostic, as written in STRESS_TESTS.md on 2026-12-30, on the 120 drawn
build symbol days and on hand built books. No check reads LC.

    python diag_1ms.py --raw DIR --out ../results/diag_1ms [--jobs 2] [--only DAY_SYMBOL ...]
    python diag_1ms.py --summary ../results/diag_1ms

Per symbol day it replays the zero latency trader and the delayed trader at the six delays (front, walk the
book, trades only fills) with counters, and stops if the values differ from the stored replay values by a
single bit. Checks 1, 6, 9 and 10 read the stored premia, inputs and mean values; check 4 reads the raw files
again with their exchange timestamps; check 7 runs on hand built books.
"""

import argparse
import hashlib
import json
import math
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "solver"))
import diag_kernel as K  # noqa: E402
import engine as E  # noqa: E402
import fast_engine as F  # noqa: E402
import real_window as RW  # noqa: E402
import tardis  # noqa: E402

ROOT = HERE.parent
REPLAY = ROOT / "results" / "replay"
VALUES = ROOT / "data" / "replay_values"
INPUTS = ROOT / "results" / "build_inputs_v4"
MANIFEST = ROOT / "data" / "MANIFEST.md"
DELAYS_MS = (1, 10, 50, 100, 250, 500)
T = 10.0
WIN_US = 10_000           # check 4, either side
MARKOUTS_US = (100_000, 1_000_000)   # check 3, set before the run
F_CAP = 2_000_000
SN_CAP = 10_000


def settings():
    return [E.Setting("zero", queue="front")] + [E.Setting("delay", d, "front", "walk", "section3") for d in DELAYS_MS]


def sha(b):
    return hashlib.sha256(b).hexdigest()


def commit_stamp():
    top = ROOT.parent
    c = subprocess.run(["git", "-C", str(top), "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
    d = subprocess.run(["git", "-C", str(top), "status", "--porcelain", "--", str(HERE)], capture_output=True,
                       text=True)
    return c.stdout.strip() + ("+changes" if d.stdout.strip() else "")


def floor_ticks(u, tick):
    return np.floor(u / tick + 1e-9)


# ---- check 1 and the premia part of check 6 ----

def check1(prem, tick, dticks):
    out = {}
    for d in DELAYS_MS:
        u = prem[d]
        fin = np.isfinite(u)
        ft = floor_ticks(u[fin], tick).astype(np.int64)
        gap = dticks - ft
        below = gap > 0
        # below the zero latency price only because of the floor: the premium itself is at or above it
        by_floor = below & (u[fin] >= dticks * tick - 1e-12)
        h = {str(int(k)): int(v) for k, v in zip(*np.unique(gap[below], return_counts=True))}
        out[str(d)] = {"decisions": int(u.size), "priced": int(fin.sum()), "pull": int(np.sum(u == math.inf)),
                       "market": int(np.sum(u == -math.inf)), "below_zero_price": int(below.sum()),
                       "below_share": float(below.mean()) if fin.any() else None,
                       "below_by_floor_only": int(by_floor.sum()),
                       "above_zero_price": int((gap < 0).sum()), "gap_ticks_hist": h,
                       "zero_tick": int((ft == 0).sum()),
                       "mean_floor_loss_ticks": float(np.mean(u[fin] / tick - ft)) if fin.any() else None}
    return out


# ---- check 10 ----

def check10(inp, prem, model):
    from msdp import core
    sigma, delta, mu, tick = inp["sigma_per_sqrt_s"], inp["delta"], inp["mu_buy_per_s"], inp["tick"]
    out = {}
    for d in DELAYS_MS:
        dt = d / 1000
        p = -math.expm1(-mu * dt)
        hb = core.hbar(delta, mu, T)
        u = np.asarray(prem[d], float)
        ur = u.copy()
        fin = np.isfinite(u)
        ur[fin] = floor_ticks(u[fin], tick) * tick
        h = core.policy_value(u, dt, delta, p / dt, sigma)
        hr = core.policy_value(ur, dt, delta, p / dt, sigma)
        out[str(d)] = {"lc_registered": model[str(d)]["lc_section3"], "lc_policy_unrounded": 1 - h / hb,
                       "lc_rounded_premia": 1 - hr / hb}
    return out


# ---- check 4: raw files again, with exchange timestamps ----

def l2_chunks_ex(path, chunk=tardis.CHUNK):
    cols = ["timestamp", "local_timestamp", "is_snapshot", "side", "price", "amount"]
    for df in pd.read_csv(path, usecols=cols, chunksize=chunk,
                          dtype={"timestamp": np.int64, "local_timestamp": np.int64, "side": "category",
                                 "price": np.float64, "amount": np.float64},
                          true_values=["true"], false_values=["false"]):
        yield (df["local_timestamp"].to_numpy(), df["timestamp"].to_numpy(), df["is_snapshot"].to_numpy(dtype=bool),
               (df["side"].to_numpy() == "ask").astype(np.int8), df["price"].to_numpy(), df["amount"].to_numpy())


def check4(l2_path, tr_path, tick):
    df = pd.read_csv(tr_path, usecols=["timestamp", "local_timestamp", "side", "price", "amount"],
                     dtype={"timestamp": np.int64, "local_timestamp": np.int64, "side": "category",
                            "price": np.float64, "amount": np.float64})
    o = np.argsort(df["local_timestamp"].to_numpy(), kind="stable")
    tl = df["local_timestamp"].to_numpy()[o]
    tex = df["timestamp"].to_numpy()[o]
    tb = (df["side"].to_numpy() == "buy")[o]
    tpi, _ = tardis.ticks(df["price"].to_numpy()[o], tick)
    tq = df["amount"].to_numpy()[o]
    bsel = tb
    b_ex, b_px, b_q, b_tl = tex[bsel], tpi[bsel], tq[bsel], tl[bsel]
    nb = len(b_ex)
    order = np.argsort(b_ex, kind="stable")
    ex_sorted = b_ex[order]
    best_d = np.full(nb, np.iinfo(np.int64).max, np.int64)
    best_sign = np.zeros(nb, np.int8)
    best_dloc = np.zeros(nb, np.int64)
    best_eq = np.zeros(nb, np.int8)
    t_qobs = np.zeros(nb)
    t_ba = np.zeros(nb, np.int64)
    t_pos = np.zeros(1, np.int64)
    ask = bidu = None
    g = np.zeros(F.N_G, np.int64)
    lo = None
    carry = None
    tpos = 0
    for lt, lex, ls, lside, lpx, la in l2_chunks_ex(l2_path):
        lpi, _ = tardis.ticks(lpx, tick)
        if lo is None:
            lo, size = F.bounds(lpi)
            ask, bidu = np.zeros(size), np.zeros(size)
            g[[F.G_CUR, F.G_BB, F.G_BA, F.G_HI]] = -1
            g[F.G_LO] = size
        rows = (lt, lex, ls, lside, lpi, la)
        if carry is not None:
            rows = tuple(np.concatenate([c, r]) for c, r in zip(carry, rows))
        cut = rows[0][-1]
        keep = rows[0] < cut
        carry = tuple(r[~keep] for r in rows)
        rows = tuple(r[keep] for r in rows)
        tend = np.searchsorted(tl, cut, side="left")
        _pass4(rows, (tl[tpos:tend], tex[tpos:tend], tb[tpos:tend], tpi[tpos:tend], tq[tpos:tend]), ask, bidu, g, lo,
               b_ex, b_px, b_q, order, ex_sorted, best_d, best_sign, best_dloc, best_eq, t_qobs, t_ba, t_pos, b_tl)
        tpos = tend
    _pass4(carry, (tl[tpos:], tex[tpos:], tb[tpos:], tpi[tpos:], tq[tpos:]), ask, bidu, g, lo,
           b_ex, b_px, b_q, order, ex_sorted, best_d, best_sign, best_dloc, best_eq, t_qobs, t_ba, t_pos, b_tl)
    if t_pos[0] != nb:
        raise RuntimeError("buy trades seen and buy trades listed differ")
    m = best_d <= WIN_US
    nm = int(m.sum())
    seen = t_ba >= 0
    return {"buy_trades": nb, "matched_within_10ms": nm,
            "exchange_order": {"trade_first": int(np.sum(m & (best_sign < 0))),
                               "drop_first": int(np.sum(m & (best_sign > 0))),
                               "same_ms": int(np.sum(m & (best_sign == 0)))},
            "local_order": {"drop_before_trade": int(np.sum(m & (best_dloc > 0))),
                            "same_local_ts": int(np.sum(m & (best_dloc == 0))),
                            "trade_before_drop": int(np.sum(m & (best_dloc < 0)))},
            "drop_size_equals_trade": int(np.sum(m & (best_eq == 1))),
            "trade_at_empty_ask_level": int(np.sum(t_qobs == 0)),
            "trade_above_best_ask": int(np.sum(seen & (b_px > t_ba))),
            "trade_at_best_ask": int(np.sum(seen & (b_px == t_ba))),
            "trade_below_best_ask": int(np.sum(seen & (b_px < t_ba))),
            "no_ask_shown": int(np.sum(~seen))}


def _pass4(l2, tr, ask, bidu, g, lo, b_ex, b_px, b_q, order, ex_sorted, best_d, best_sign, best_dloc, best_eq,
           t_qobs, t_ba, t_pos, b_tl):
    lt, lex, ls, lside, lpi, la = l2
    tl, tex, tb, tpi, tq = tr
    ts = np.concatenate([lt, tl])
    o = np.argsort(ts, kind="stable")
    ex = np.concatenate([lex, tex])[o]
    kind = np.concatenate([np.full(len(lt), E.LEVEL, np.int8), np.full(len(tl), E.TRADE, np.int8)])[o]
    side = np.concatenate([lside.astype(np.int8), tb.astype(np.int8)])[o]
    px = np.concatenate([lpi, tpi]).astype(np.int64)[o]
    q = np.concatenate([la, tq]).astype(np.float64)[o]
    snap = np.concatenate([ls.astype(bool), np.zeros(len(tl), bool)])[o]
    K.trade_book_pass(ts[o], ex, kind, side, px, q, snap, ask, bidu, g, lo, b_ex, b_px, b_q, order, ex_sorted,
                      best_d, best_sign, best_dloc, best_eq, t_qobs, t_ba, t_pos, b_tl, WIN_US)


# ---- the instrumented replay (checks 2, 3, 5, 6, 8 and the real day part of 7) ----

class DiagRun:
    def __init__(self, st, prem, tick, delta, eps, lo, size, qty):
        ns = len(st)
        self.tick, self.qty = float(tick), float(qty)
        self.dticks = math.floor(delta / tick + 1e-9)
        self.T_us = int(round(T * 1e6))
        self.close_off = self.T_us + max(s.delay_ms for s in st) * 1000 + 1
        self.eps = np.asarray(eps, np.int64)
        self.lo = int(lo)
        self.bid, self.ask = np.zeros(int(size)), np.zeros(int(size))
        self.g = np.zeros(F.N_G, np.int64)
        self.g[[F.G_CUR, F.G_BB, F.G_BA, F.G_HI]] = -1
        self.g[F.G_LO] = int(size)
        self.vals = np.full((ns, len(self.eps)), np.nan)
        self.trader = np.array([F.ZERO if s.trader == "zero" else F.DELAY for s in st], np.int8)
        self.dly = np.array([s.delay_ms * 1000 for s in st], np.int64)
        us = [prem[s.delay_ms] if s.trader == "delay" else np.zeros(0) for s in st]
        self.m = np.array([len(u) for u in us], np.int64)
        w = max(1, int(self.m.max()) + 1)
        self.ptk = np.zeros((ns, w), np.int64)
        self.pkd = np.zeros((ns, w), np.int8)
        for s, u in enumerate(us):
            for k, x in enumerate(u):
                pt = E.premium_ticks(x, tick)
                if pt is None:
                    self.pkd[s, k] = F.P_NONE
                elif pt == "market":
                    self.pkd[s, k] = F.P_MARKET
                else:
                    self.pkd[s, k], self.ptk[s, k] = F.P_PRICE, pt
        self.left, self.cash = np.zeros(ns), np.zeros(ns)
        self.done, self.has, self.pk = (np.zeros(ns, np.int8) for _ in range(3))
        self.oA, self.oB = np.zeros(ns), np.zeros(ns)
        self.opx, self.ppx, self.b0, self.kk = (np.zeros(ns, np.int64) for _ in range(4))
        self.nxt = np.full(ns, F.INF, np.int64)
        self.rest_ts = np.zeros(ns, np.int64)
        self.rest_A = np.zeros(ns)
        self.pz = np.full(ns, -1, np.int64)
        self.C = np.zeros((ns, K.N_C))
        self.C[:, K.C_LAST_MIN] = -1
        self.Fr = np.zeros((F_CAP, K.N_F))
        self.nf = np.zeros(1, np.int64)
        self.last_touch = np.full(2, -2, np.int64)
        self.SN = np.zeros((SN_CAP, 3), np.int64)
        self.nsn = np.zeros(1, np.int64)
        self.touch = []

    def feed(self, ev, final=False):
        a = [np.ascontiguousarray(ev[k], t) for k, t in (("ts", np.int64), ("kind", np.int8), ("side", np.int8),
                                                       ("px", np.int64), ("q", np.float64), ("snap", np.bool_))]
        TM = np.zeros((len(a[0]) + 1, 3), np.int64)
        ntm = np.zeros(1, np.int64)
        K.run_chunk_diag(*a, 0, final, self.bid, self.ask, self.lo, self.g, self.eps, self.vals,
                         self.trader, self.dly, self.m, self.ptk, self.pkd,
                         self.qty, self.tick, self.dticks, self.T_us, self.close_off,
                         self.left, self.cash, self.done, self.has, self.opx, self.oA, self.oB,
                         self.pk, self.ppx, self.b0, self.nxt, self.kk,
                         self.rest_ts, self.rest_A, self.pz, self.C, self.Fr, self.nf, TM, ntm, self.last_touch,
                         self.SN, self.nsn)
        self.touch.append(TM[:ntm[0]].copy())


def fills_summary(Fr, s, tick, qty, tm_ts, mid):
    f = Fr[Fr[:, K.F_S] == s]
    if len(f) == 0:
        return {"fills": 0}
    at = f[:, K.F_KIND] == 0
    p = f[:, K.F_P]
    mid0 = (f[:, K.F_BB] + f[:, K.F_BA]) / 2
    cleared = (f[:, K.F_POST_Q] == 0) | (f[:, K.F_POST_BA] > p) | (f[:, K.F_POST_BA] < 0)
    out = {"fills": int(len(f)), "qty": float(f[:, K.F_Q].sum() / qty), "at_price": int(at.sum()),
           "through": int((~at).sum()),
           "order_at_best_ask": float(np.mean(p == f[:, K.F_BA])),
           "one_tick_spread": float(np.mean(f[:, K.F_BA] - f[:, K.F_BB] == 1)),
           "ask_level_cleared": float(np.mean(cleared)),
           "queue_ahead_before_fill_units_median": float(np.median(f[at, K.F_A_BEFORE]) / qty) if at.any() else None,
           "queue_ahead_before_fill_units_mean": float(np.mean(f[at, K.F_A_BEFORE]) / qty) if at.any() else None,
           "queue_ahead_at_placement_units_median": float(np.median(f[:, K.F_A_REST]) / qty),
           "queue_ahead_at_placement_units_mean": float(np.mean(f[:, K.F_A_REST]) / qty),
           "order_age_ms_median": float(np.median(f[:, K.F_AGE]) / 1000),
           "price_vs_b0_ticks_mean": float(np.mean(p - f[:, K.F_B0]))}
    for h in MARKOUTS_US:
        j = np.searchsorted(tm_ts, f[:, K.F_TS] + h, side="right") - 1
        ok = j >= 0
        m1 = np.where(ok, mid[np.maximum(j, 0)], np.nan)
        dm = m1 - mid0
        out[f"mid_move_{h // 1000}ms_ticks_mean"] = float(np.nanmean(dm))
        out[f"mid_up_{h // 1000}ms_share"] = float(np.nanmean(dm > 0))
        out[f"mid_down_{h // 1000}ms_share"] = float(np.nanmean(dm < 0))
        out[f"mid_minus_price_{h // 1000}ms_ticks_mean"] = float(np.nanmean(m1 - p))
    return out


def run_one(key, raw, out_dir):
    c0 = time.process_time()
    day, sym = key.split("_", 1)
    out = Path(out_dir) / f"{key}.json"
    if out.exists():
        raise FileExistsError(out)
    res_raw = (REPLAY / f"{key}.json").read_bytes()
    res = json.loads(res_raw)
    vf = VALUES / f"{key}.npz"
    if tardis.sha256(vf) != res["provenance"]["values_file"]["sha256"]:
        raise ValueError(f"{vf} differs from the hash in its results file")
    z = np.load(vf)
    inp, tick, delta = res["inputs"], res["inputs"]["tick"], res["inputs"]["delta"]
    dticks = inp["delta_ticks"]
    prem = {d: z[f"premia_{d}ms"] for d in DELAYS_MS}
    for d in DELAYS_MS:
        if sha(np.ascontiguousarray(prem[d], np.float64).tobytes()) != res["premia"][str(d)]["sha256_float64"]:
            raise ValueError("stored premia differ from the results file")
    rows = tardis.manifest_rows(tardis.committed_manifest(MANIFEST))
    names = [tardis.file_name(k, day, sym) for k in tardis.KINDS]
    for n in names:
        f = Path(raw) / n
        if rows.get(n) != (f.stat().st_size, tardis.sha256(f)):
            raise ValueError(f"{n} has no matching manifest row at HEAD")
    st = settings()
    keys = [s.key() for s in st]
    stored_keys = list(z["keys"])
    eps = z["episodes"]
    qty = float(res["unit"])
    trades = RW.trades_with_amount(Path(raw) / names[1])
    feeds = F.stream(tardis.l2_chunks(Path(raw) / names[0]), trades, tick)
    run = None
    for ev, last, first in feeds:
        if run is None:
            lo, size = F.bounds(first)
            run = DiagRun(st, prem, tick, delta, eps, lo, size, qty)
        run.feed(ev, final=last)
    same = all(np.array_equal(run.vals[i], z["values"][stored_keys.index(k)], equal_nan=True)
               for i, k in enumerate(keys))
    if not same:
        raise RuntimeError(f"{key}: counted replay differs from the stored values")
    C = run.C
    nf = int(run.nf[0])
    Fr = run.Fr[:min(nf, F_CAP)]
    tm = np.concatenate(run.touch) if run.touch else np.zeros((0, 3), np.int64)
    tm_ts, mid = tm[:, 0], (tm[:, 1] + tm[:, 2]) / 2.0
    mid = np.where((tm[:, 1] < 0) | (tm[:, 2] < 0), np.nan, mid)
    ep_live = int(C[0, K.C_EPIS])
    per = {}
    for i, s in enumerate(st):
        c = C[i]
        name = "zero" if s.trader == "zero" else f"{s.delay_ms}ms"
        r = {"episodes": int(c[K.C_EPIS])}
        if s.trader == "zero":
            r.update({"keeps_place_per_episode": c[K.C_Z_KEEP] / max(ep_live, 1),
                      "reprices_per_episode": c[K.C_Z_REPRICE] / max(ep_live, 1)})
        else:
            r.update({"decisions_priced": int(c[K.C_DEC]), "decisions_below_zero_price": int(c[K.C_DEC_BELOW]),
                      "landings": int(c[K.C_LAND]), "landings_marketable": int(c[K.C_LAND_MKT]),
                      "arrival_qty_units": c[K.C_ARR_QTY] / qty,
                      "arrival_share_of_units": c[K.C_ARR_QTY] / qty / max(ep_live, 1),
                      "arrival_price_minus_landed_price_ticks_per_unit":
                          (c[K.C_ARR_PX_VS_P] / c[K.C_ARR_QTY]) if c[K.C_ARR_QTY] > 0 else None,
                      "arrival_price_minus_b0_ticks_per_unit":
                          (c[K.C_ARR_VS_B0] / c[K.C_ARR_QTY]) if c[K.C_ARR_QTY] > 0 else None,
                      "landings_rested": int(c[K.C_LAND_REST]),
                      "same_price_relandings": int(c[K.C_SAME_PX]),
                      "same_price_relandings_per_episode": c[K.C_SAME_PX] / max(ep_live, 1),
                      "queue_added_per_same_price_relanding_units":
                          (c[K.C_SAME_PX_DA] / c[K.C_SAME_PX] / qty) if c[K.C_SAME_PX] > 0 else None,
                      "new_price_relandings": int(c[K.C_NEW_PX]), "landings_no_prior_order": int(c[K.C_NO_PRIOR]),
                      "zero_tick_decisions": int(c[K.C_ZT_LAND]), "zero_tick_landings_marketable": int(c[K.C_ZT_LAND_MKT]),
                      "market_landings": int(c[K.C_MKT_LAND]),
                      "last_market_offset_us_min": int(c[K.C_LAST_MIN]), "last_market_offset_us_max": int(c[K.C_LAST_MAX]),
                      "decisions_during_snapshot": int(c[K.C_DEC_SNAP])})
        r.update({"rests_during_snapshot": int(c[K.C_REST_SNAP]), "at_price_fill_units": c[K.C_AT_PX_QTY] / qty,
                  "through_fill_units": c[K.C_THRU_QTY] / qty, "horizon_units": c[K.C_HOR_QTY] / qty,
                  "fills": fills_summary(Fr, i, tick, qty, tm_ts, mid)})
        per[name] = r
    sn = run.SN[:min(int(run.nsn[0]), SN_CAP)]
    later = sn[1:]
    body = {"day": day, "symbol": sym, "tick": tick, "delta_ticks": dticks, "unit": qty,
            "values_match_stored": same, "fill_records": nf, "fill_records_cap": F_CAP,
            "check1": check1(prem, tick, dticks),
            "check2_3_5_6_8": per,
            "check5": {"snapshot_starts": int(run.nsn[0]), "after_opening": int(len(later)),
                       "after_opening_inside_episode": int(later[:, 1].sum()) if len(later) else 0,
                       "after_opening_times_us": [int(x) for x in later[:, 0][:20]]},
            "check6": {"zero_latency_rests_at_bid": dticks == 0},
            "check4": check4(Path(raw) / names[0], Path(raw) / names[1], tick),
            "check9": check9(res),
            "check10": check10(inp, prem, res["model"]),
            "cpu_s": time.process_time() - c0,
            "provenance": {"code_commit": commit_stamp(),
                           "results_read": [{"file": f"results/replay/{key}.json", "sha256": sha(res_raw)}],
                           "values_file": {"file": vf.name, "sha256": res["provenance"]["values_file"]["sha256"]},
                           "inputs": res["provenance"]["inputs"]}}
    out.write_text(json.dumps(body, indent=1))
    return {"key": key, "cpu_s": body["cpu_s"]}


def check9(res):
    tick = res["inputs"]["tick"]
    m = res["means"]
    out = {}
    for qn in E.RULES:
        v0, vc = m[f"zero/{qn}"]["mean"], m["cross"]["mean"]
        out[qn] = {"v0_minus_vcross_ticks": (v0 - vc) / tick}
        for d in DELAYS_MS:
            vd = m[f"{d}ms/{qn}/walk/section3"]["mean"]
            out[qn][f"v0_minus_v{d}ms_walk_ticks"] = (v0 - vd) / tick
    return out


# ---- check 7: the horizon on hand built books ----

def check7():
    """Bid 100 until just before T, 90 from 1 us before T, 80 from 1 us after. Every premium is +inf, so the
    delayed trader only sells with its last market order; the price it gets says when that order landed."""
    import model_books as MB
    T0, Tq = 1_000_000_000, 10.0
    T_us = int(Tq * 1e6)
    rows = [(T0 - 1, E.LEVEL, 0, 100, 1e9, True), (T0 - 1, E.LEVEL, 1, 1000, 1e9, True),
            (T0 + T_us - 1, E.LEVEL, 0, 90, 1e9, False), (T0 + T_us - 1, E.LEVEL, 0, 100, 0.0, False),
            (T0 + T_us + 1, E.LEVEL, 0, 80, 1e9, False), (T0 + T_us + 1, E.LEVEL, 0, 90, 0.0, False)]
    ev = MB.events(rows)
    out = {}
    from msdp import arrivals
    for d in DELAYS_MS:
        sol = arrivals.solve(0.001, 1.0, 1.0, d / 1000, Tq, arrivals="poisson")
        m = len(sol.premia["section3"])
        u = np.full(m, math.inf)
        st = [E.Setting("zero"), E.Setting("delay", d, "front", "walk", "section3"),
              E.Setting("reprice", d, "front")]
        prem = {(d, "section3"): u}
        pv = E.run_day(ev, 0, 1.0, 500.0, prem, st, T=Tq, episodes=[T0])["values"]
        fv = F.run_day(ev, 0, 1.0, 500.0, prem, st, T=Tq, episodes=[T0], lo=0, size=2000)["values"]
        out[str(d)] = {"premia": m, "slots": int(round(Tq / (d / 1000))),
                       "last_market_lands_at_us": (m + 1) * d * 1000, "T_us": T_us,
                       "plain": {k: v[0] for k, v in pv.items()}, "compiled": {k: v[0] for k, v in fv.items()}}
    return out


# ---- summary over the 120 symbol days ----

def med(x):
    x = [v for v in x if v is not None and not (isinstance(v, float) and math.isnan(v))]
    return float(np.median(x)) if x else None


def summary(out_dir):
    out_dir = Path(out_dir)
    files = sorted(f for f in out_dir.glob("2026-*.json"))
    D = [json.loads(f.read_text()) for f in files]
    S = {"symbol_days": len(D), "values_match_stored": sum(d["values_match_stored"] for d in D),
         "fill_records_over_cap": sum(d["fill_records"] > d["fill_records_cap"] for d in D)}
    # 9 first, since the kept days come from it
    gaps = np.array([d["check9"]["front"]["v0_minus_vcross_ticks"] for d in D])
    kept = gaps > 0
    c9 = {}
    for qn in E.RULES:
        g = np.array([d["check9"][qn]["v0_minus_vcross_ticks"] for d in D])
        pos = g[g > 0]
        c9[qn] = {"days_positive": int((g > 0).sum()), "days_at_or_below": int((g <= 0).sum()),
                  "median_all": float(np.median(g)), "median_positive": float(np.median(pos)),
                  "positive_under_0.05_tick": int((pos < 0.05).sum()), "positive_under_0.1_tick": int((pos < 0.1).sum()),
                  "positive_under_0.25_tick": int((pos < 0.25).sum()), "positive_under_0.5_tick": int((pos < 0.5).sum()),
                  "positive_under_1_tick": int((pos < 1).sum()),
                  "quartiles_positive": [float(x) for x in np.percentile(pos, [25, 50, 75])],
                  "v0_minus_v1ms_walk_median_all": med([d["check9"][qn]["v0_minus_v1ms_walk_ticks"] for d in D]),
                  "v0_minus_v1ms_walk_median_positive_days": med(
                      [d["check9"][qn]["v0_minus_v1ms_walk_ticks"] for d, k in zip(D, g > 0) if k])}
    S["check9"] = c9
    c1 = {}
    for dl in DELAYS_MS:
        k = str(dl)
        x = [d["check1"][k] for d in D]
        c1[k] = {"days_with_any_below": sum(v["below_zero_price"] > 0 for v in x),
                 "days_all_priced_below": sum(v["below_zero_price"] == v["priced"] and v["priced"] > 0 for v in x),
                 "below_share_median": med([v["below_share"] for v in x]),
                 "below_share_median_kept": med([v["below_share"] for v, kk in zip(x, kept) if kk]),
                 "below_by_floor_only_days": sum(v["below_by_floor_only"] > 0 for v in x),
                 "below_by_floor_only_share_of_below": (sum(v["below_by_floor_only"] for v in x) /
                                                        max(1, sum(v["below_zero_price"] for v in x))),
                 "gap_ticks_hist_total": {}, "days_zero_tick_any": sum(v["zero_tick"] > 0 for v in x),
                 "days_zero_tick_first": sum(v["zero_tick"] > 0 and v["zero_tick"] == v["priced"] for v in x),
                 "mean_floor_loss_ticks_median": med([v["mean_floor_loss_ticks"] for v in x])}
        for v in x:
            for gk, gv in v["gap_ticks_hist"].items():
                c1[k]["gap_ticks_hist_total"][gk] = c1[k]["gap_ticks_hist_total"].get(gk, 0) + gv
    S["check1"] = c1
    P = [d["check2_3_5_6_8"] for d in D]
    z = [p["zero"] for p in P]
    c2 = {"zero": {"keeps_place_per_episode_median": med([v["keeps_place_per_episode"] for v in z]),
                   "reprices_per_episode_median": med([v["reprices_per_episode"] for v in z])}}
    for dl in DELAYS_MS:
        x = [p[f"{dl}ms"] for p in P]
        c2[f"{dl}ms"] = {"same_price_relandings_per_episode_median": med([v["same_price_relandings_per_episode"] for v in x]),
                         "same_price_share_of_rested_landings_median": med(
                             [v["same_price_relandings"] / v["landings_rested"] if v["landings_rested"] else None for v in x]),
                         "queue_added_per_same_price_relanding_units_median": med(
                             [v["queue_added_per_same_price_relanding_units"] for v in x])}
    for nm in ["zero"] + [f"{dl}ms" for dl in DELAYS_MS]:
        fs = [p[nm]["fills"] for p in P]
        c2.setdefault(nm, {})
        for f in ("queue_ahead_before_fill_units_median", "queue_ahead_at_placement_units_median",
                  "order_age_ms_median"):
            c2[nm][f + "_median_over_days"] = med([v.get(f) for v in fs])
        c2[nm]["days_with_passive_fills"] = sum(v["fills"] > 0 for v in fs)
        c2[nm]["passive_fill_units_median"] = med([p[nm]["at_price_fill_units"] + p[nm]["through_fill_units"]
                                                  for p in P])
    S["check2"] = c2
    c3 = {}
    one_tick = np.array([d["delta_ticks"] == 1 for d in D])
    for nm in ("zero", "1ms"):
        fs = [p[nm]["fills"] for p in P]
        c3[nm] = {}
        for f in ("order_at_best_ask", "one_tick_spread", "ask_level_cleared", "mid_move_100ms_ticks_mean",
                  "mid_up_100ms_share", "mid_down_100ms_share", "mid_move_1000ms_ticks_mean", "mid_up_1000ms_share",
                  "mid_down_1000ms_share", "mid_minus_price_1000ms_ticks_mean", "price_vs_b0_ticks_mean"):
            c3[nm][f + "_median_all"] = med([v.get(f) for v in fs])
            c3[nm][f + "_median_delta_one_tick"] = med([v.get(f) for v, o in zip(fs, one_tick) if o])
        c3[nm]["fills_total"] = int(sum(v["fills"] for v in fs))
        c3[nm]["through_total"] = int(sum(v.get("through", 0) for v in fs))
    c3["days_delta_one_tick"] = int(one_tick.sum())
    S["check3"] = c3
    c4keys = ["buy_trades", "matched_within_10ms", "drop_size_equals_trade", "trade_at_empty_ask_level",
              "trade_above_best_ask", "trade_at_best_ask", "trade_below_best_ask", "no_ask_shown"]
    c4 = {k: int(sum(d["check4"][k] for d in D)) for k in c4keys}
    for grp in ("exchange_order", "local_order"):
        c4[grp] = {k: int(sum(d["check4"][grp][k] for d in D)) for k in D[0]["check4"][grp]}
    c4["drop_before_trade_local_share_of_matched_median_over_days"] = med(
        [d["check4"]["local_order"]["drop_before_trade"] / d["check4"]["matched_within_10ms"]
         if d["check4"]["matched_within_10ms"] else None for d in D])
    S["check4"] = c4
    S["check5"] = {"days_with_later_snapshot": sum(d["check5"]["after_opening"] > 0 for d in D),
                   "later_snapshots": sum(d["check5"]["after_opening"] for d in D),
                   "later_inside_episode": sum(d["check5"]["after_opening_inside_episode"] for d in D),
                   "rests_during_snapshot": int(sum(p[nm]["rests_during_snapshot"] for p in P for nm in p)),
                   "decisions_during_snapshot": int(sum(p[f"{dl}ms"]["decisions_during_snapshot"] for p in P
                                                        for dl in DELAYS_MS))}
    c6 = {"days_zero_latency_at_bid": sum(d["check6"]["zero_latency_rests_at_bid"] for d in D)}
    for dl in DELAYS_MS:
        x = [p[f"{dl}ms"] for p in P]
        c6[f"{dl}ms"] = {"days_with_zero_tick_decisions": sum(v["zero_tick_decisions"] > 0 for v in x),
                         "zero_tick_decisions": int(sum(v["zero_tick_decisions"] for v in x)),
                         "zero_tick_landings_marketable": int(sum(v["zero_tick_landings_marketable"] for v in x))}
    S["check6"] = c6
    # -1 is a day where every episode sold out before the last market order
    c7 = {"last_market_offset_us": {str(dl): [min(p[f"{dl}ms"]["last_market_offset_us_min"] for p in P
                                                  if p[f"{dl}ms"]["last_market_offset_us_min"] >= 0),
                                             max(p[f"{dl}ms"]["last_market_offset_us_max"] for p in P)]
                                    for dl in DELAYS_MS},
          "days_sold_out_before_last_market_order": {str(dl): sum(p[f"{dl}ms"]["last_market_offset_us_min"] < 0
                                                                  for p in P) for dl in DELAYS_MS},
          "premia_count_plus_one_equals_slots_all_days": all(
              d["check1"][str(dl)]["decisions"] + 1 == int(round(T * 1000 / dl)) for d in D for dl in DELAYS_MS)}
    S["check7_real_days"] = c7
    c8 = {}
    for dl in DELAYS_MS:
        x = [p[f"{dl}ms"] for p in P]
        c8[str(dl)] = {"marketable_share_of_landings_median": med(
                           [v["landings_marketable"] / v["landings"] if v["landings"] else None for v in x]),
                       "arrival_share_of_units_median": med([v["arrival_share_of_units"] for v in x]),
                       "arrival_share_of_units_median_kept": med([v["arrival_share_of_units"] for v, k in zip(x, kept) if k]),
                       "arrival_price_minus_b0_ticks_median": med([v["arrival_price_minus_b0_ticks_per_unit"] for v in x]),
                       "passive_share_of_units_median": med([(v["at_price_fill_units"] + v["through_fill_units"]) /
                                                             max(1, v["episodes"]) for v in x]),
                       "horizon_share_of_units_median": med([v["horizon_units"] / max(1, v["episodes"]) for v in x])}
    z8 = {"passive_share_of_units_median": med([(v["at_price_fill_units"] + v["through_fill_units"]) / max(1, v["episodes"]) for v in z]),
          "horizon_share_of_units_median": med([v["horizon_units"] / max(1, v["episodes"]) for v in z])}
    c8["zero"] = z8
    S["check8"] = c8
    c10 = {}
    for dl in DELAYS_MS:
        k = str(dl)
        reg = np.array([d["check10"][k]["lc_registered"] for d in D])
        unr = np.array([d["check10"][k]["lc_policy_unrounded"] for d in D])
        rnd = np.array([d["check10"][k]["lc_rounded_premia"] for d in D])
        c10[k] = {"registered_median_all": float(np.median(reg)), "rounded_median_all": float(np.median(rnd)),
                  "registered_median_kept": float(np.median(reg[kept])), "rounded_median_kept": float(np.median(rnd[kept])),
                  "max_abs_policy_unrounded_minus_registered": float(np.max(np.abs(unr - reg)))}
    S["check10"] = c10
    S["kept_days"] = int(kept.sum())
    S["cpu_s_total"] = sum(d["cpu_s"] for d in D)
    S["provenance"] = {"code_commit": commit_stamp(), "files": len(D)}
    (out_dir / "summary.json").write_text(json.dumps(S, indent=1))
    return S


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--raw")
    p.add_argument("--out", default=str(ROOT / "results" / "diag_1ms"))
    p.add_argument("--jobs", type=int, default=2)
    p.add_argument("--only", nargs="*")
    p.add_argument("--summary", action="store_true")
    p.add_argument("--check7", action="store_true")
    a = p.parse_args()
    out = Path(a.out)
    if a.summary:
        print(json.dumps(summary(out), indent=1))
        return
    out.mkdir(parents=True, exist_ok=True)
    if a.check7:
        f = out / "check7_hand_built.json"
        if f.exists():
            sys.exit(f"{f} exists")
        f.write_text(json.dumps({"check7": check7(), "code_commit": commit_stamp()}, indent=1))
        return
    if commit_stamp().endswith("+changes") and not a.only:
        sys.exit("code has uncommitted changes; commit before a run")
    keys = a.only or sorted(f.stem for f in REPLAY.glob("2026-*.json"))
    keys = [k for k in keys if not (out / f"{k}.json").exists()]
    with ProcessPoolExecutor(a.jobs, max_tasks_per_child=1) as ex:
        for r in ex.map(run_one, keys, [a.raw] * len(keys), [str(out)] * len(keys)):
            print(json.dumps(r), flush=True)


if __name__ == "__main__":
    main()
