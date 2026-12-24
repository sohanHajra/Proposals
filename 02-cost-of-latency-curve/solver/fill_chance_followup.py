"""P2 follow up, set under Deviations in PREDICTIONS_fill_chance.md after the run.

    python fill_chance_followup.py      # results/fill_chance_followup.json
"""

import json
import math
import sys

import mpmath as mp

from fill_chance import rng
from msdp import arrivals
from run_checks import RESULTS, commit, log_uniform, plain

mp.mp.dps = 50


def main():
    c0 = commit()
    if c0.endswith("+changes"):
        sys.exit(f"uncommitted solver code: {c0}")
    g = rng(2)
    rows = []
    # the same draws, in the same order, as the first part of check_P2
    for _ in range(1000):
        n = int(g.choice((20, 40, 100, 200, 1000, 10000)))
        x = log_uniform(g, 1e-4, 5.0)
        p = arrivals.buyer_chance(x, 1.0, "poisson")
        err = abs(math.expm1(n * math.log1p(-p) + x * n))
        if err <= 1e-12:
            continue
        X = mp.mpf(x)
        exact = abs(mp.expm1(n * mp.log(1 - (1 - mp.exp(-X))) + X * n))
        bound = 4 * n * 2.0**-53 * (math.exp(x) + x)
        rows.append({"n": n, "mu_dt": x, "double_err": err, "exact_err": float(exact), "bound": bound,
                     "ok": bool(exact <= 1e-40 and err <= bound)})
    out = {"missed": len(rows), "smallest_mu_dt_missed": min(r["mu_dt"] for r in rows),
           "worst_double_err": max(r["double_err"] for r in rows),
           "worst_exact_err": max(r["exact_err"] for r in rows),
           "worst_err_over_bound": max(r["double_err"] / r["bound"] for r in rows),
           "rows": rows, "pass": all(r["ok"] for r in rows),
           "provenance": {"code_commit": c0, "inputs": []}}
    (RESULTS / "fill_chance_followup.json").write_text(json.dumps(out, indent=1, default=plain) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    main()
