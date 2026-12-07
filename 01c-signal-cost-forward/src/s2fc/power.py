"""How likely the verdict is to pass, by the true mean slope, for 6, 8 and 10 days (Why 8 days).

Each day's true slope is drawn around a chosen mean with the spread of the twelve 01.b slopes, plus
the noise inside a day (the mean standard error read off the 01.b intervals). dS(500 ms) is the slope
times the mean 01.b ratio. A day's interval is the estimate plus or minus 1.96 standard errors.
Item 3 of the verdict is a mean slope of at least half the 01.b mean. Seed 1, 100,000 draws.
This reads the 01.b C1 results under 01.b's pricing, which is also 01.c's primary pricing.

  python -m s2fc.power
"""
import glob
import json

import numpy as np
from scipy import stats

from .paths import REPO


def main():
    sl, ds, se = [], [], []
    for f in sorted(glob.glob(str(REPO / "01b-signal-cost-confirm" / "results" / "test" / "*" / "c1.json"))):
        w = json.load(open(f))["C1"]["walk"]
        sl.append(w["slope_bps_per_logms"]["est"]); ds.append(w["mean_dS_500ms"]["mean"])
        c = w["slope_bps_per_logms"]["ci95"]; se.append((c[1] - c[0]) / 3.92)
    sl = np.array(sl); ds = np.array(ds)
    m, s = sl.mean(), sl.std(ddof=1); ratio = ds / sl; sem = np.mean(se)
    print("days %d mean %.4f sd %.4f ratio dS/slope %.2f..%.2f within day se %.4f" % (len(sl), m, s, ratio.min(), ratio.max(), sem))
    rng = np.random.default_rng(1)

    def p(mu, N, k, floor=m / 2, sims=100000, sd=s):
        x = rng.normal(mu, sd, (sims, N)); e = x + rng.normal(0, sem, (sims, N))
        above = (e - 1.96 * sem > 0).sum(1); below = (e + 1.96 * sem < 0).sum(1)
        d = e * ratio.mean(); dok = (d >= 0.1).sum(1)
        ok = (above >= k) & (below == 0) & (dok >= k) & (e.mean(1) >= floor)
        return ok.mean()

    for N, k in [(6, 5), (8, 7), (10, 9)]:
        tc = stats.t.ppf(.975, N - 1)
        pi = stats.t.ppf(.975, 11) * s * np.sqrt(1 / N + 1 / 12)
        print(N, k, "mean halfwidth %.4f" % (tc * s / np.sqrt(N)), "PI for mean of N new days [%.4f, %.4f]" % (m - pi, m + pi),
              " ".join("mu=%.3f:%.3f" % (mu, p(mu, N, k)) for mu in [m, 0.07, 0.055, 0.047, 0.04, 0.03, 0.0]))
    print("7 of 7:", " ".join("mu=%.3f:%.3f" % (mu, p(mu, 7, 7)) for mu in [m, 0.07, 0.055, 0.047]))
    print("sd x2, N=8:", " ".join("mu=%.3f:%.3f" % (mu, p(mu, 8, 7, sd=2 * s)) for mu in [m, 0.07, 0.055]))
    print("floor slope for dS>=0.1: %.4f" % (0.1 / ratio.mean()))


if __name__ == "__main__":
    main()
