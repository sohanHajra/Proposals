"""The replay on real build days, one symbol day per process: premia from the day's own sigma, delta and mu,
the unit fixed beforehand in units_DAY.json, every episode at the six delays under both resting fill rules.

    python real_day.py DAY --raw DIR --out results/replay [--symbols S ...] [--jobs 2] [--v2]

--v2 adds the settings decided on 2026-12-31 (replay README): the old resend rule beside every delayed
setting and the drop then trade sensitivity at 1 and 10 ms.

--grid10 (with --v2) starts an episode every 10 s instead of every 30 s, the change appended to ENGINE.md on
2027-01-01. The compiled engine holds one episode at a time, so the day runs as three 30 s grids offset by 0,
10 and 20 s, each its own FastRun fed the same events, and the values are put back in time order. The 0 s grid
is the 30 s grid, with the same random queue seed, so it gives the 30 s values exactly; the 10 and 20 s grids
take seeds (20261128, 10) and (20261128, 20).

Writes DAY_SYMBOL.json (LCs, means, counts, premia summary, stamp) and the per episode values with the full
premia to --values, outside git, hashed in the JSON. Refuses to start if any output it would write exists.
"""

import argparse
import datetime as dt
import hashlib
import json
import math
import os
import resource
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "solver"))
import engine as E  # noqa: E402
import fast_engine as F  # noqa: E402
import real_window as RW  # noqa: E402
import tardis  # noqa: E402
import units  # noqa: E402

ROOT = HERE.parent
MANIFEST = ROOT / "data" / "MANIFEST.md"
INPUTS = ROOT / "results" / "build_inputs_v4"
DELAYS_MS = (1, 10, 50, 100, 250, 500)
T = 10.0
COUNTING = "section3"
DEDUPE_MS = (1, 10)
GRID10_S = 10
GRID10_OFFSETS_S = (0, 10, 20)


def grid10_seed(off):
    return (20261128,) if off == 0 else (20261128, off)


def settings(delays=DELAYS_MS):
    st = [E.Setting("cross")]
    for bt in (False, True):
        st += [E.Setting("zero", queue=q, bid_through=bt) for q in E.RULES]
        st += [E.Setting("delay", d, q, a, COUNTING, bt) for d in delays for q in E.RULES for a in E.ARRIVALS]
        st += [E.Setting("reprice", d, q, bid_through=bt) for d in delays for q in E.RULES]
    return st


def settings_v2(delays=DELAYS_MS):
    """The 115 settings above, then resend="reset" for every delayed one, then dedupe at 1 and 10 ms for the
    zero latency and delayed traders under walk the book and trades only fills."""
    st = settings(delays)
    for bt in (False, True):
        st += [E.Setting("delay", d, q, a, COUNTING, bt, resend="reset") for d in delays for q in E.RULES
               for a in E.ARRIVALS]
    for w in DEDUPE_MS:
        st += [E.Setting("zero", queue=q, dedupe_ms=w) for q in E.RULES]
        st += [E.Setting("delay", d, q, "walk", COUNTING, dedupe_ms=w) for d in delays for q in E.RULES]
    return st


def premia(sigma, delta, mu, delays=DELAYS_MS):
    """Rule A premia for the replay (Section 3) and the model LC under both countings."""
    from msdp import arrivals
    prem, model = {}, {}
    for d in delays:
        sol = arrivals.solve(sigma, delta, mu, d / 1000, T, arrivals="poisson")
        prem[(d, COUNTING)] = sol.premia[COUNTING]
        model[d] = {"n": sol.n, "r": sol.r, "mu_dt": sol.mu_dt, "p": sol.p, "hbar": sol.hbar,
                    "lc_section3": float(sol.lc["section3"]), "lc_figure6": float(sol.lc["figure6"])}
    return prem, model


def zero_key(k):
    parts = k.split("/")
    bt = "/bid_through" if "bid_through" in parts else ""
    dd = "".join(f"/{x}" for x in parts if x.startswith("dd"))
    q = parts[2] if parts[0] == "reprice" else parts[1]
    return f"zero/{q}{bt}{dd}"


def measure(values, keys):
    """Mean value of every setting and the LC of every delayed and repricing setting against V(0) under its
    own queue and fill rule, over episodes where all three traders have a value."""
    v = {k: np.asarray(values[k], float) for k in keys}
    means = {k: {"mean": float(np.nanmean(x)) if np.isfinite(x).any() else None, "n": int(np.isfinite(x).sum())}
             for k, x in v.items()}
    lcs = {}
    for k in keys:
        if k == "cross" or k.startswith("zero"):
            continue
        a, b, c = v[zero_key(k)], v[k], v["cross"]
        ok = np.isfinite(a) & np.isfinite(b) & np.isfinite(c)
        if not ok.any():
            lcs[k] = {"lc": None, "episodes_used": 0}
            continue
        num, den = a[ok].mean() - b[ok].mean(), a[ok].mean() - c[ok].mean()
        lcs[k] = {"lc": float(num / den) if den != 0 else None, "episodes_used": int(ok.sum()),
                  "v0_minus_vcross": float(den)}
    return means, lcs


def premia_summary(u, tick):
    u = np.asarray(u, float)
    fin = u[np.isfinite(u)]
    return {"count": int(u.size), "pull": int(np.sum(u == math.inf)), "market": int(np.sum(u == -math.inf)),
            "first": float(u[0]) if u.size else None, "last": float(u[-1]) if u.size else None,
            "min": float(fin.min()) if fin.size else None, "max": float(fin.max()) if fin.size else None,
            "first_ticks": E.premium_ticks(float(u[0]), tick) if u.size else None,
            "sha256_float64": hashlib.sha256(np.ascontiguousarray(u, np.float64).tobytes()).hexdigest()}


def replay(feeds, st, prem, tick, delta, eps, qty):
    """Feeds as fast_engine.stream yields them. Returns the result and the run."""
    run = None
    for ev, last, first in feeds:
        if run is None:
            lo, size = F.bounds(first)
            run = F.FastRun(st, prem, tick, delta, eps, lo, size, qty, T)
        run.feed(ev, final=last)
    return run.result(), run


def replay_grid10(feeds, st, prem, tick, delta, day0, qty):
    """The 10 s grid as three interleaved 30 s grids, one FastRun each, all fed the same events. Returns the
    merged result (values in time order, counts and skips summed), the episode start times and the runs."""
    n = 86400 // E.SPACING_S
    subs = [[day0 + (off + k * E.SPACING_S) * 1_000_000 for k in range(n)] for off in GRID10_OFFSETS_S]
    runs = None
    for ev, last, first in feeds:
        if runs is None:
            lo, size = F.bounds(first)
            runs = [F.FastRun(st, prem, tick, delta, e, lo, size, qty, T, seed=grid10_seed(off))
                    for e, off in zip(subs, GRID10_OFFSETS_S)]
        for r in runs:
            r.feed(ev, last)
    parts = [r.result() for r in runs]
    m = len(parts)
    eps = [0] * (m * n)
    for j, e in enumerate(subs):
        eps[j::m] = e
    if eps != [day0 + k * GRID10_S * 1_000_000 for k in range(86400 // GRID10_S)]:
        raise ValueError("merged episodes are not the 10 s grid")
    values = {}
    for k in parts[0]["values"]:
        v = [0.0] * (m * n)
        for j, r in enumerate(parts):
            v[j::m] = r["values"][k]
        values[k] = v
    res = {"values": values, "episodes": sum(r["episodes"] for r in parts)}
    for c in ("skipped", "short_book", "no_bid_at_decision"):
        res[c] = sum(r[c] for r in parts)
    # dropped level updates are a count over the day's book, the same in every run, so it is taken once
    if len({r["dropped"] for r in parts}) != 1:
        raise ValueError("the three runs dropped different level updates")
    res["dropped"] = parts[0]["dropped"]
    res["counts"] = {k: [sum(r["counts"][k][i] for r in parts) for i in range(len(parts[0]["counts"][k]))]
                     for k in parts[0]["counts"]}
    res["by_offset"] = [{"offset_s": off, "seed": list(grid10_seed(off)), "episodes": r["episodes"],
                         "skipped": r["skipped"], "dropped": r["dropped"]} for off, r in zip(GRID10_OFFSETS_S, parts)]
    return res, eps, runs


def rel(f):
    return Path(os.path.relpath(Path(f).resolve(), ROOT.resolve())).as_posix()


def commit_stamp():
    top = ROOT.parent
    c = subprocess.run(["git", "-C", str(top), "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
    d = subprocess.run(["git", "-C", str(top), "status", "--porcelain", "--", str(HERE),
                        str(ROOT / "solver" / "msdp")], capture_output=True, text=True)
    return c.stdout.strip() + ("+changes" if d.stdout.strip() else "")


def run_one(day, sym, raw, out_dir, values_dir, inputs_file, unit_row, unit_file, v2=False, grid10=False):
    c0, w0 = time.process_time(), time.time()
    out = Path(out_dir) / f"{day}_{sym}.json"
    vf = Path(values_dir) / f"{day}_{sym}.npz"
    if out.exists() or vf.exists():
        raise FileExistsError(f"{out} or {vf} exists")
    inp_raw = Path(inputs_file).read_bytes()
    inp = json.loads(inp_raw)
    if "error" in inp:
        return {"symbol": sym, "skipped": inp["error"]}
    sigma, delta, mu, tick = inp["sigma_per_sqrt_s"], inp["delta"], inp["mu_buy_per_s"], inp["tick"]
    if unit_row["tick"] != tick:
        raise ValueError("units file and inputs disagree on the tick")
    rows = tardis.manifest_rows(tardis.committed_manifest(MANIFEST))
    names = [tardis.file_name(k, day, sym) for k in tardis.KINDS]
    stamp_inputs = []
    for n in names:
        f = Path(raw) / n
        h = tardis.sha256(f)
        if rows.get(n) != (f.stat().st_size, h):
            raise ValueError(f"{n} has no matching manifest row at HEAD")
        stamp_inputs.append({"file": n, "sha256": h, "manifest": "data/MANIFEST.md"})
    t_solve = time.process_time()
    prem, model = premia(sigma, delta, mu)
    t_solve = time.process_time() - t_solve
    qty = float(unit_row["unit"])
    day0 = int(dt.datetime.strptime(day, "%Y-%m-%d").replace(tzinfo=dt.timezone.utc).timestamp()) * 1_000_000
    spacing = GRID10_S if grid10 else E.SPACING_S
    eps = [day0 + k * spacing * 1_000_000 for k in range(86400 // spacing)]
    st = settings_v2() if v2 else settings()
    keys = [s.key() for s in st]
    trades = RW.trades_with_amount(Path(raw) / names[1])
    feeds = F.stream(tardis.l2_chunks(Path(raw) / names[0]), trades, tick)
    first_mid = []

    def checked(fs):
        for ev, last, first in fs:
            if not first_mid:
                lv = ev["kind"] == E.LEVEL
                _, bb, ba = units.touch_after_first(ev["ts"][lv], ev["snap"][lv], ev["side"][lv], ev["px"][lv],
                                                    ev["q"][lv])
                first_mid.append((bb + ba) / 2 * tick)
                if abs(first_mid[0] - unit_row["mid"]) > 1e-9 * unit_row["mid"]:
                    raise ValueError("opening mid differs from the units file")
            yield ev, last, first

    t_rep = time.process_time()
    if grid10:
        res, eps_run, _ = replay_grid10(checked(feeds), st, prem, tick, delta, day0, qty)
        if eps_run != eps:
            raise ValueError("episode grid mismatch")
    else:
        res, run = replay(checked(feeds), st, prem, tick, delta, eps, qty)
    t_rep = time.process_time() - t_rep
    means, lcs = measure(res["values"], keys)
    vals = np.array([res["values"][k] for k in keys], float)
    vf.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(vf, keys=np.array(keys), values=vals, episodes=np.array(eps, np.int64),
                        **{f"premia_{d}ms": np.asarray(prem[(d, COUNTING)], float) for d in DELAYS_MS})
    ru = resource.getrusage(resource.RUSAGE_SELF)
    body = {"day": day, "symbol": sym, "T": T, "spacing_s": spacing, "counting_in_replay": COUNTING,
            "inputs": {"sigma_per_sqrt_s": sigma, "delta": delta, "mu_buy_per_s": mu, "tick": tick,
                       "delta_ticks": math.floor(delta / tick + 1e-9)},
            "unit": unit_row["unit"], "unit_notional_binds": unit_row["notional_binds"], "opening_mid": first_mid[0],
            "episodes": res["episodes"], "skipped": res["skipped"], "short_book": res["short_book"],
            "no_bid_at_decision": res["no_bid_at_decision"], "dropped_level_updates": res["dropped"],
            "values_missing": int(np.isnan(vals).sum()), "values": int(vals.size), "settings": len(keys),
            "model": {str(d): model[d] for d in DELAYS_MS},
            "premia": {str(d): premia_summary(prem[(d, COUNTING)], tick) for d in DELAYS_MS},
            "means": means, "lc": lcs,
            "counts": {"columns": ["same_price_landings_resting", "fills_at_own_price", "fills_from_above",
                                   "dedupes"],
                       "episodes_run": res["episodes"] - res["skipped"], "by_setting": res["counts"]},
            "rules": {"settings": "v2" if v2 else "base", "delayed_resend_default": "keep",
                      "dedupe_ms": list(DEDUPE_MS) if v2 else [],
                      **({"episode_grid": "10 s, appended to ENGINE.md 2027-01-01, run as three 30 s grids offset "
                                          "0, 10, 20 s", "by_offset": res["by_offset"]} if grid10 else {})},
            "cpu_s": time.process_time() - c0, "solve_cpu_s": t_solve, "replay_cpu_s": t_rep,
            "wall_s": time.time() - w0, "peak_rss_mb": ru.ru_maxrss / 1024,
            "input_bytes": sum((Path(raw) / n).stat().st_size for n in names),
            "provenance": {"code_commit": commit_stamp(), "inputs": stamp_inputs,
                           "results_read": [{"file": rel(inputs_file), "sha256": hashlib.sha256(inp_raw).hexdigest()},
                                            {"file": rel(unit_file),
                                             "sha256": hashlib.sha256(Path(unit_file).read_bytes()).hexdigest()}],
                           "values_file": {"file": vf.name, "sha256": tardis.sha256(vf), "kept": "outside git"},
                           "random_queue_seed": ("(20261128, setting index) on the 0 s grid, (20261128, offset s, "
                                                 "setting index) on the 10 and 20 s grids") if grid10 else
                           "engine default (20261128, setting index)"}}
    out.write_text(json.dumps(body, indent=1))
    return {"symbol": sym, "cpu_s": body["cpu_s"], "wall_s": body["wall_s"], "peak_rss_mb": body["peak_rss_mb"]}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("day")
    p.add_argument("--raw", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--values", default=str(ROOT / "data" / "replay_values"))
    p.add_argument("--symbols", nargs="*")
    p.add_argument("--jobs", type=int, default=2)
    p.add_argument("--inputs", default=str(INPUTS))
    p.add_argument("--units", help="default OUT/units_DAY.json")
    p.add_argument("--v2", action="store_true")
    p.add_argument("--grid10", action="store_true")
    a = p.parse_args()
    if a.grid10 and not a.v2:
        sys.exit("--grid10 runs only with --v2")
    out = Path(a.out)
    unit_file = Path(a.units) if a.units else out / f"units_{a.day}.json"
    units = json.loads(unit_file.read_text())["units"]
    syms = a.symbols or list(units)
    todo = []
    for s in syms:
        o, v = out / f"{a.day}_{s}.json", Path(a.values) / f"{a.day}_{s}.npz"
        if o.exists() or v.exists():
            sys.exit(f"{o} or {v} exists; not running")
        todo.append(s)
    if commit_stamp().endswith("+changes"):
        sys.exit("code has uncommitted changes; commit before a run")
    w0 = time.time()
    with ProcessPoolExecutor(a.jobs, max_tasks_per_child=1) as ex:
        futs = [ex.submit(run_one, a.day, s, a.raw, out, a.values, Path(a.inputs) / f"{a.day}_{s}.json", units[s], unit_file,
                          a.v2, a.grid10)
                for s in todo]
        done = []
        for s, f in zip(todo, futs):
            r = f.result()
            done.append(r)
            print(json.dumps(r), flush=True)
    log = {"day": a.day, "symbols": done, "wall_s": time.time() - w0, "jobs": a.jobs, "machine": "2 cores, 7 GB",
           "provenance": {"code_commit": commit_stamp(), "inputs": []}}
    k = 0
    while (out / f"run_{a.day}_{k}.json").exists():
        k += 1
    (out / f"run_{a.day}_{k}.json").write_text(json.dumps(log, indent=1))


if __name__ == "__main__":
    main()
