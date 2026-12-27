"""lambda, the size of mid changes, and tick model LC beside Brownian LC for one build symbol day.

    python tick_inputs.py DAY SYMBOL --trades F (--ticker F | --l2 F) --tick X --out results/tick/DAY_SYMBOL.json

Same mid series and day as sigma (build_inputs.py). T = 10 s, rule A, both countings.
Refuses to write over a results file that exists.
"""

import argparse
import datetime as dt
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "solver"))
import build_inputs  # noqa: E402
import measures  # noqa: E402
import probe_l2  # noqa: E402
import tardis  # noqa: E402
from msdp import arrivals, tick  # noqa: E402

T = 10.0


def mid_changes(t, mid, day0, tick_size):
    """Changes of the mid in half ticks. Differences that round to zero are float noise, not changes."""
    keep = (t >= day0) & (t < day0 + measures.DAY_S * 1_000_000)
    x = mid[keep] / (tick_size / 2)
    g = np.rint(x)
    halves = np.diff(g).astype(np.int64)
    noise = int(np.count_nonzero((np.diff(x) != 0) & (halves == 0)))
    return halves[halves != 0], float(np.max(np.abs(x - g))), noise


def describe(halves):
    a = np.abs(halves)
    s = np.sign(halves)
    return {"changes": int(halves.size), "lam_per_s": halves.size / measures.DAY_S,
            "median_ticks": float(np.median(a)) / 2, "rms_ticks": float(np.sqrt(np.mean(a.astype(float) ** 2))) / 2,
            "share_half_tick": float(np.mean(a == 1)), "share_one_tick": float(np.mean(a == 2)),
            "share_up": float(np.mean(s > 0)), "share_same_sign_as_previous": float(np.mean(s[1:] == s[:-1])),
            "sum_sq_per_s": None}


def cached(folder, path, load):
    if not folder:
        return load()
    f = Path(folder) / (probe_l2.sha256(path) + ".npz")
    if f.exists():
        z = np.load(f)
        return tuple(z[f"a{i}"] for i in range(len(z.files)))
    out = load()
    f.parent.mkdir(parents=True, exist_ok=True)
    np.savez(f, **{f"a{i}": x for i, x in enumerate(out)})
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("day", choices=build_inputs.BUILD_DAYS)
    p.add_argument("symbol")
    p.add_argument("--trades", required=True)
    p.add_argument("--ticker")
    p.add_argument("--l2")
    p.add_argument("--tick", type=float, required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--cache", help="folder for parsed copies of the input files, keyed by their sha256")
    a = p.parse_args()
    out = Path(a.out)
    if out.exists():
        sys.exit(f"{out} exists; not writing over it")
    day0 = int(dt.datetime.strptime(a.day, "%Y-%m-%d").replace(tzinfo=dt.timezone.utc).timestamp()) * 1_000_000
    src, mid_file = ("book_ticker", a.ticker) if a.ticker else ("incremental_book_L2", a.l2)
    load = (lambda: build_inputs.from_ticker(a.ticker)) if a.ticker else (lambda: build_inputs.from_l2(a.l2, a.tick))
    t, bid, ask = cached(a.cache, mid_file, load)
    mid = (bid + ask) / 2
    tt, _, buy, tex = cached(a.cache, a.trades, lambda: tardis.trades(a.trades, exch=True))
    sigma = measures.sigma_per_sqrt_s(t, mid, day0)
    delta = build_inputs.tw_spread(t, bid, ask, day0)
    mu = measures.mu_buy_orders(tt, tex, buy, day0)
    halves, off_grid, noise = mid_changes(t, mid, day0, a.tick)
    lam = halves.size / measures.DAY_S
    desc = describe(halves)
    desc["sum_sq_per_s"] = float(np.sum((halves * a.tick / 2) ** 2)) / measures.DAY_S
    desc["largest_distance_from_half_tick_grid"] = off_grid
    desc["float_noise_changes_left_out"] = noise
    sizes, counts = np.unique(np.abs(halves), return_counts=True)
    law = {int(k): int(c) for k, c in zip(sizes, counts)}

    readings = {"one_tick": (a.tick, tick.ONE_STEP),
                "same_variance": (sigma / math.sqrt(lam), tick.ONE_STEP),
                "measured_jumps": (a.tick / 2, law)}
    ksm = measures.ticks_in_window(t, mid, day0, tick=a.tick)
    res = {"day": a.day, "symbol": a.symbol, "mid_from": src, "tick": a.tick, "T": T,
           "sigma_per_sqrt_s": sigma, "delta": delta, "mu_buy_per_s": mu, "lam_per_s": lam,
           "mid_changes": desc, "jump_law_half_ticks": [[k, c] for k, c in law.items()],
           "readings": {k: {"h": h, "q": tick.cross_chance(h, delta, j),
                            "variance_per_s": lam * h * h * sum(w * kk * kk for kk, w in j.items()) / sum(j.values()),
                            "hbar": tick.hbar(delta, mu, lam, tick.cross_chance(h, delta, j), T)}
                        for k, (h, j) in readings.items()},
           "by_delay": {}}
    for d in measures.DELAYS_MS:
        dtt = d / 1000
        b = arrivals.solve(sigma, delta, mu, dtt, T, arrivals="poisson")
        row = {"r": sigma * math.sqrt(dtt) / delta, "mu_dt": mu * dtt, "lam_dt": lam * dtt,
               "mean_mid_changes": ksm[d]["mean"], "ksm_flag": ksm[d]["flag_mean_below_1"],
               "brownian": {"lc": b.lc}, "tick": {}}
        for k, (h, j) in readings.items():
            s = tick.solve(h, delta, mu, lam, dtt, T, j)
            row["tick"][k] = {"lc": s.lc, "lc_plain": s.lc_plain,
                              "brownian_premia_lc": {c: tick.brownian_policy_lc(sigma, h, delta, mu, lam, dtt, T, c, j)
                                                     for c in ("section3", "figure6")}}
        res["by_delay"][str(d)] = row
        print(d, json.dumps({k: round(v["lc"]["section3"], 6) for k, v in row["tick"].items()}),
              round(b.lc["section3"], 6), flush=True)
    top = HERE.parent.parent
    c = subprocess.run(["git", "-C", str(top), "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
    dirty = subprocess.run(["git", "-C", str(top), "status", "--porcelain", "--", str(HERE), str(HERE.parent / "solver"),
                            ":!" + str(HERE.parent / "solver" / "results")], capture_output=True, text=True)
    res["provenance"] = {"code_commit": c.stdout.strip() + ("+changes" if dirty.stdout.strip() else ""),
                         "inputs": [{"file": Path(f).name, "sha256": probe_l2.sha256(f), "manifest": "data/MANIFEST.md"}
                                    for f in (mid_file, a.trades)]}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
