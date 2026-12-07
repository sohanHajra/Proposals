"""Follow up on the D0 arms missing their known values in the main run (see README, Limits).

Batch means first, from the batches already on disk, to see if the error bars are too narrow.
Then 20 million fresh paths at 10, 100 and 500 ms. Rule, written before the new run: a real
bias if any |z| > 3 or the six z scores give a chi square p below 0.01, else chance.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from mc import run_batch  # noqa: E402
from model import dp, load_config  # noqa: E402
from run import BATCHES, RESULTS, c_grid, n_slots  # noqa: E402

cfg, p = load_config()
h = p["hbar"]
mc = json.loads((RESULTS / "mc.json").read_text())


def d0b_exact(dt, n):
    return -p["delta"] * (math.exp(-p["mu"] * p["T"]) - (1 - p["mu"] * dt) ** n) / h


def z_scores(gs, g2s, n_per, target):
    N = n_per * len(gs)
    m = gs.sum() / N
    se = math.sqrt((g2s.sum() / N - m * m) / N)
    se_bm = (gs / n_per).std(ddof=1) / math.sqrt(len(gs))
    return {"cost": m / h, "target": target, "z": (m / h - target) / (se / h),
            "se_ratio_batch_means": se_bm / se}


out = {"batch_means": {}, "fresh": {}}
for ms in cfg["dt_ms"]:
    fs = sorted((BATCHES / "eval" / f"dt{ms:g}ms").glob("b*.json"))
    bs = [json.loads(f.read_text()) for f in fs]
    gap = np.array([b["gap"] for b in bs])
    gap2 = np.array([b["gap2"] for b in bs])
    tgt = mc["points"][f"{ms:g}"]["D0b_cost_exact"]
    out["batch_means"][f"{ms:g}"] = {"D0e": z_scores(gap[:, 1], gap2[:, 1], cfg["batch"], 0.0),
                                     "D0b": z_scores(gap[:, 2], gap2[:, 2], cfg["batch"], tgt)}
ratios = [v[a]["se_ratio_batch_means"] for v in out["batch_means"].values() for a in ("D0e", "D0b")]
out["batch_means_se_ratio_median"] = float(np.median(ratios))

NB = 200
cs = c_grid(cfg)
zs = []
for ms in (10, 100, 500):
    dt = ms / 1000.0
    n = n_slots(p["T"], dt)
    u = dp(n, dt, p["delta"], p["mu"], p["sigma"])[1]
    gs, g2s = [], []
    for b in range(NB):
        rng = np.random.default_rng(np.random.SeedSequence([20261207, 3, ms * 1000, b]))
        _, _, gap, gap2, _ = run_batch(rng, cfg["batch"], n, dt, p["delta"], p["mu"], p["sigma"], u, cs)
        gs.append(gap[:3])
        g2s.append(gap2[:3])
    gs, g2s = np.array(gs), np.array(g2s)
    r = {"paths": NB * cfg["batch"],
         "D0e": z_scores(gs[:, 1], g2s[:, 1], cfg["batch"], 0.0),
         "D0b": z_scores(gs[:, 2], g2s[:, 2], cfg["batch"], d0b_exact(dt, n))}
    out["fresh"][f"{ms:g}"] = r
    zs += [r["D0e"]["z"], r["D0b"]["z"]]
out["fresh_max_abs_z"] = float(max(abs(z) for z in zs))
out["fresh_chi2_p"] = float(1 - stats.chi2.cdf(sum(z * z for z in zs), len(zs)))
out["bias"] = bool(out["fresh_max_abs_z"] > 3 or out["fresh_chi2_p"] < 0.01)
(RESULTS / "d0_check.json").write_text(json.dumps(out, indent=1))
print(json.dumps({k: out[k] for k in ("batch_means_se_ratio_median", "fresh_max_abs_z", "fresh_chi2_p", "bias")}))
