"""Checks for the two options decided on 2026-12-31 (replay README), run before the replay under them.

    python check_v2.py windows --raw DIR --out results/fast_engine/check_2026-12-31.json
    python check_v2.py stored --raw DIR --out results/fast_engine/stored_reset_2026-12-31.json DAY_SYMBOL ...
    python check_v2.py recovery --out results/fast_engine/recovery_keep_2026-12-31.json

windows: plain and compiled engines on the two real BTCUSDT windows of the 2026-12-29 check, every trader
under resend keep and reset and dedupe off, 1 and 10 ms, at all six delays, values and counts compared.
stored: the compiled engine with resend="reset" and dedupe off on whole build symbol days, against the
stored per episode values of results/replay, whose hashes are checked first.
recovery: the recovery test's books with the new default, against the stored recovery values, and keep
against reset, on the first episodes of every point and delay.
"""

import argparse
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "solver"))
import engine as E  # noqa: E402
import fast_engine as F  # noqa: E402
import real_day as RD  # noqa: E402
import real_window as RW  # noqa: E402
import tardis  # noqa: E402
import time_fast as TF  # noqa: E402

ROOT = HERE.parent


def settings_windows(delays=RW.DELAYS_MS):
    st = [E.Setting("cross")]
    for bt in (False, True):
        for w in (None, 1, 10):
            st += [E.Setting("zero", queue=q, bid_through=bt, dedupe_ms=w) for q in E.RULES]
            st += [E.Setting("reprice", d, q, bid_through=bt, dedupe_ms=w) for d in delays for q in E.RULES]
            st += [E.Setting("delay", d, q, a, "section3", bt, r, w) for d in delays for q in E.RULES
                   for a in E.ARRIVALS for r in E.RESENDS]
    return st


def compare(a, b):
    out = TF.compare(a, b)
    out["counts_identical"] = a["counts"] == b["counts"]
    out["identical"] &= out["counts_identical"]
    tot = np.array(list(b["counts"].values())).sum(axis=0)
    out["counts_total"] = dict(zip(["same_price_landings_resting", "fills_at_own_price", "fills_from_above",
                                    "dedupes"], [int(x) for x in tot]))
    return out


def one_window(raw, t_from, t_to, prem, st):
    ev, lo, size = RW.window(raw / TF.L2, raw / TF.TR, TF.TICK, t_from, t_to)
    qty = RW.unit(RW.first_touch_mid(ev, TF.TICK), TF.MIN_QTY, TF.STEP, TF.NOTIONAL)
    eps = [t for t in range(TF.DAY0, TF.DAY0 + 86_400_000_000, 30_000_000) if t >= t_from and t + 10_600_000 < t_to]
    c, w = TF.cpu(), time.perf_counter()
    b = F.run_day(ev, TF.DAY0, TF.TICK, TF.DELTA, prem, st, qty=qty, episodes=eps, lo=lo, size=size)
    fc = TF.cpu() - c
    c = TF.cpu()
    a = E.run_day(ev, TF.DAY0, TF.TICK, TF.DELTA, prem, st, qty=qty, episodes=eps)
    pc = TF.cpu() - c
    return {"from_us": t_from, "to_us": t_to, "events": int(len(ev["ts"])), "episodes": len(eps), "qty": qty,
            "settings": len(st), "compare": compare(a, b), "plain_cpu_s": pc, "compiled_cpu_s": fc}


def windows(a):
    raw = Path(a.raw)
    rows = tardis.manifest_rows(tardis.committed_manifest(ROOT / "data" / "MANIFEST.md"))
    inputs = []
    for f in (TF.L2, TF.TR):
        h = tardis.sha256(raw / f)
        if rows.get(f) != ((raw / f).stat().st_size, h):
            sys.exit(f"{f} has no matching manifest row")
        inputs.append({"file": f, "sha256": h, "manifest": "data/MANIFEST.md"})
    prem, _ = RW.premia(TF.SIGMA, TF.DELTA, TF.MU)
    st = settings_windows()
    res = {"symbol_day": "BTCUSDT 2026-10-01",
           "windows": [one_window(raw, TF.DAY0, TF.DAY0 + 20 * 60_000_000, prem, st),
                       one_window(raw, TF.DAY0 + 810 * 60_000_000, TF.DAY0 + 830 * 60_000_000, prem, st)]}
    res["identical"] = all(w["compare"]["identical"] for w in res["windows"])
    return res, inputs


def stored(a):
    """Reset settings in the stored run's order, so the random queue draws line up with it too."""
    raw = Path(a.raw)
    rows = tardis.manifest_rows(tardis.committed_manifest(ROOT / "data" / "MANIFEST.md"))
    st = [E.Setting(s.trader, s.delay_ms, s.queue, s.arrival, s.counting, s.bid_through,
                    resend="reset" if s.trader == "delay" else "keep") for s in RD.settings()]
    out, inputs = {"symbol_days": []}, []
    for ds in a.days:
        day, sym = ds.split("_", 1)
        body = json.loads((ROOT / "results" / "replay" / f"{ds}.json").read_text())
        vf = ROOT / "data" / "replay_values" / f"{ds}.npz"
        h = tardis.sha256(vf)
        if h != body["provenance"]["values_file"]["sha256"]:
            sys.exit(f"{vf} hash differs from its results file")
        z = np.load(vf)
        prem = {}
        for d in RD.DELAYS_MS:
            u = z[f"premia_{d}ms"]
            if hashlib.sha256(np.ascontiguousarray(u, np.float64).tobytes()).hexdigest() != \
                    body["premia"][str(d)]["sha256_float64"]:
                sys.exit(f"{ds} premia at {d} ms differ from the results file")
            prem[(d, RD.COUNTING)] = u
        names = [tardis.file_name(k, day, sym) for k in tardis.KINDS]
        for n in names:
            if rows.get(n) != ((raw / n).stat().st_size, tardis.sha256(raw / n)):
                sys.exit(f"{n} has no matching manifest row")
            inputs.append({"file": n, "sha256": rows[n][1], "manifest": "data/MANIFEST.md"})
        c = TF.cpu()
        trades = RW.trades_with_amount(raw / names[1])
        feeds = F.stream(tardis.l2_chunks(raw / names[0]), trades, body["inputs"]["tick"])
        res, _ = RD.replay(feeds, st, prem, body["inputs"]["tick"], body["inputs"]["delta"], list(z["episodes"]),
                           float(body["unit"]))
        keys = list(z["keys"])
        bad = []
        for s in st:
            k = s.key()
            old = k.replace("/reset", "")
            if not np.array_equal(np.asarray(res["values"][k], float), z["values"][keys.index(old)], equal_nan=True):
                bad.append(old)
        out["symbol_days"].append({"symbol_day": ds, "values_file_sha256": h, "settings": len(st),
                                   "values_compared": int(z["values"].size), "settings_differing": bad,
                                   "identical": not bad, "cpu_s": TF.cpu() - c})
    out["identical"] = all(x["identical"] for x in out["symbol_days"])
    return out, inputs


def recovery(a):
    import recovery as R
    import model_books as MB
    out = {"cells": []}
    for point in range(len(R.POINTS)):
        for d in R.DELAYS_MS:
            n_eps = 40 if d < 50 else 200
            _, sigma, mu, _ = R.POINTS[point]
            n = int(round(R.T * 1000 / d))
            eps = [R.T0 + e * R.SPACING_US for e in range(n_eps)]
            cols = []
            for e in range(n_eps):
                rng = np.random.default_rng(np.random.SeedSequence([R.SEED, point, d, e]))
                cols.append(MB.episode_arrays(rng, eps[e], d * 1000, n + 1, sigma, R.DELTA, mu, R.DELTA / 1000,
                                              R.START, eps[e] + R.T * 1e6 + d * 1000))
            ev = MB.sort_events({k: np.concatenate([c[k] for c in cols]) for k in cols[0]})
            from msdp import arrivals
            sol = arrivals.solve(sigma, R.DELTA, mu, d / 1000, R.T, arrivals="poisson")
            prem = {(d, c): u for c, u in sol.premia.items()}
            keep = R.settings(d)
            reset = [E.Setting(s.trader, s.delay_ms, s.queue, s.arrival, s.counting, s.bid_through,
                               resend="reset" if s.trader == "delay" else "keep") for s in keep]
            rk = F.run_day(ev, 0, R.DELTA / 1000, R.DELTA, prem, keep, episodes=eps, lo=R.LO, size=R.SIZE)
            rr = F.run_day(ev, 0, R.DELTA / 1000, R.DELTA, prem, reset, episodes=eps, lo=R.LO, size=R.SIZE)
            z = np.load(ROOT / "data" / "recovery_values" / f"{R.POINTS[point][0]}_{d}ms.npz")
            zk = list(z["keys"])
            diff_reset = [s.key() for s, t in zip(keep, reset)
                          if not np.array_equal(rk["values"][s.key()], rr["values"][t.key()], equal_nan=True)]
            diff_stored = [s.key() for s in keep if s.key() in zk and not np.array_equal(
                np.asarray(rk["values"][s.key()], float), z["values"][zk.index(s.key())][:n_eps], equal_nan=True)]
            kept = sum(v[0] for k, v in rk["counts"].items() if "ms/" in k)
            out["cells"].append({"point": R.POINTS[point][0], "delay_ms": d, "episodes": n_eps,
                                 "settings": len(keep), "same_price_landings_kept": int(kept),
                                 "keep_vs_reset_differing": diff_reset, "keep_vs_stored_differing": diff_stored,
                                 "stored_keys_compared": sum(s.key() in zk for s in keep)})
    out["identical"] = all(not c["keep_vs_reset_differing"] and not c["keep_vs_stored_differing"]
                           for c in out["cells"])
    return out, []


def main():
    p = argparse.ArgumentParser()
    p.add_argument("what", choices=("windows", "stored", "recovery"))
    p.add_argument("days", nargs="*")
    p.add_argument("--raw")
    p.add_argument("--out", required=True)
    a = p.parse_args()
    out = Path(a.out)
    if out.exists():
        sys.exit(f"{out} exists; not writing over it")
    c0 = TF.cpu()
    res, inputs = {"windows": windows, "stored": stored, "recovery": recovery}[a.what](a)
    top = ROOT.parent
    c = subprocess.run(["git", "-C", str(top), "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
    d = subprocess.run(["git", "-C", str(top), "status", "--porcelain", "--", str(HERE)], capture_output=True,
                       text=True)
    res["cpu_s"] = TF.cpu() - c0
    res["provenance"] = {"code_commit": c.stdout.strip() + ("+changes" if d.stdout.strip() else ""),
                         "machine": "2 cores, 7 GB", "inputs": inputs}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != "provenance"}, indent=1)[:3000])


if __name__ == "__main__":
    main()
