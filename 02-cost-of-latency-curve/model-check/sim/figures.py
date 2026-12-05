"""The two figures in results/, from results/dp.json and results/mc.json."""

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from model import corollary1, load_config  # noqa: E402

RES = HERE.parent / "results"
Z = 1.96


def main():
    cfg, p = load_config()
    dpj = json.loads((RES / "dp.json").read_text())
    mc = json.loads((RES / "mc.json").read_text())
    ms = np.array(mc["dt_ms"], dtype=float)
    pts = [mc["points"][f"{m:g}"] for m in mc["dt_ms"]]

    def arm(name, key="cost", se="cost_se"):
        return np.array([q[name][key] for q in pts]), np.array([q[name][se] for q in pts])

    # cost against delay, log axes, with the closed form
    fig, ax = plt.subplots(figsize=(6.4, 4.4))
    dense = np.logspace(np.log10(ms.min()), np.log10(ms.max()), 200)
    ax.plot(dense, 100 * corollary1(dense / 1000, p["delta"], p["sigma"]), color="0.35", lw=1.4,
            label="closed form (Corollary 1)")
    dms = sorted(float(k) for k in dpj["literal"])
    ax.plot(dms, [100 * dpj["literal"][f"{m:g}"] for m in dms], "o", ms=3.5, mfc="none", color="C0",
            label="exact dynamic program")
    y, e = arm("L")
    ax.errorbar(ms, 100 * y, yerr=100 * Z * e, fmt="x", color="C3", ms=5, capsize=2,
                label="simulated latency model (L)")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("latency $\\Delta t$ (ms)")
    ax.set_ylabel("latency cost (% of the cost of immediacy)")
    ax.set_title("Goldman Sachs parameters from Moallemi and Sağlam (2013)", fontsize=10)
    ax.legend(fontsize=8, frameon=False)
    ax.grid(True, which="both", lw=0.3, alpha=0.5)
    fig.tight_layout()
    fig.savefig(RES / "cost_vs_latency.png", dpi=150)

    # the four arms side by side, and their ratios to L
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4.2))
    for name, lab, col in (("L", "L, latency", "C3"), ("D1", "D1, Almgren", "C2"),
                           ("D0b", "D0, chance $\\mu\\Delta t$", "C1"), ("D0e", "D0, chance $1-e^{-\\mu\\Delta t}$", "C0")):
        y, e = arm(name)
        a1.errorbar(ms, 100 * y, yerr=100 * Z * e, fmt="o-", ms=3, lw=1, capsize=2, color=col, label=lab)
    a1.axhline(0, color="0.5", lw=0.6)
    a1.set_xscale("log")
    a1.set_xlabel("$\\Delta t$ (ms)")
    a1.set_ylabel("cost against C (% of the cost of immediacy)")
    a1.legend(fontsize=8, frameon=False)
    for key, lab, col in (("D1_over_L", "D1 / L", "C2"), ("D0b_over_L", "D0 ($\\mu\\Delta t$) / L", "C1"),
                          ("D0e_over_L", "D0 ($1-e^{-\\mu\\Delta t}$) / L", "C0")):
        y = np.array([q[key]["ratio"] for q in pts])
        e = np.array([q[key]["se"] for q in pts])
        a2.errorbar(ms, y, yerr=Z * e, fmt="o-", ms=3, lw=1, capsize=2, color=col, label=lab)
    a2.axhline(0, color="0.5", lw=0.6)
    a2.set_xscale("log")
    a2.set_xlabel("$\\Delta t$ (ms)")
    a2.set_ylabel("ratio of costs")
    a2.legend(fontsize=8, frameon=False)
    for a in (a1, a2):
        a.grid(True, which="both", lw=0.3, alpha=0.5)
    fig.suptitle("Bars are 95% intervals, a million paths per point", fontsize=9)
    fig.tight_layout()
    fig.savefig(RES / "arms.png", dpi=150)
    print("wrote results/cost_vs_latency.png and results/arms.png")


if __name__ == "__main__":
    main()
