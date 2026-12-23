"""LC tabulated over (log r, log mu*T), one table per slot count n and counting.

The table stores G = (LC - LC0) / r, which stays of order one, and a bicubic spline joins the nodes.
At a fixed T and delay, n is fixed and mu*T = n * mu*dt, so this is a table over (r, mu*dt) per delay.
"""

import hashlib
import json
import math
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.interpolate import RectBivariateSpline

from . import core

CORE = Path(core.__file__)


def code_hash():
    return hashlib.sha256(CORE.read_bytes()).hexdigest()


def lc0_groups(mu_dt, n, counting):
    m = n - 1 if counting == "section3" else n
    muT = mu_dt * n
    return (math.exp(m * math.log1p(-mu_dt)) - math.exp(-muT)) / -math.expm1(-muT)


def _node(args):
    logr, logmuT, n = args
    r, muT = math.exp(logr), math.exp(logmuT)
    sol = core.solve_groups(r, muT / n, n)
    return [(sol.lc[c] - lc0_groups(muT / n, n, c)) / r for c in core.COUNTINGS]


R_RANGE = (1e-3, 50.0)
MUT_MIN = 1e-3
NX, NY = 81, 61
NS = (10000, 1000, 200, 100, 40, 20)


def muT_max(n):
    return min(1000.0, n / 2.0)


def grid(n, r_range=R_RANGE, muT_min=MUT_MIN, nx=NX, ny=NY):
    x = np.linspace(math.log(r_range[0]), math.log(r_range[1]), nx)
    y = np.linspace(math.log(muT_min), math.log(muT_max(n)), ny)
    return x, y


def _row(args):
    n, x, y = args
    return np.array([_node((x, b, n)) for b in y])


def build_rows(cache, ns, budget=float("inf"), workers=2, **g):
    """Fills cache/<n>/<row>.npy, skipping rows already there. Stops starting rows after budget seconds."""
    cache = Path(cache)
    t0 = time.time()
    todo = []
    for n in ns:
        x, y = grid(n, **g)
        (cache / str(n)).mkdir(parents=True, exist_ok=True)
        todo += [(n, i, x[i], y) for i in range(len(x)) if not (cache / str(n) / f"{i:03d}.npy").exists()]
    with Pool(workers) as pool:
        for k in range(0, len(todo), workers):
            if time.time() - t0 > budget:
                break
            part = todo[k:k + workers]
            for (n, i, _, _), vals in zip(part, pool.map(_row, [(n, x, y) for n, _, x, y in part])):
                np.save(cache / str(n) / f"{i:03d}.npy", vals)
    left = sum(1 for n in ns for i in range(len(grid(n, **g)[0]))
               if not (cache / str(n) / f"{i:03d}.npy").exists())
    return left, time.time() - t0


def assemble(cache, path, ns, meta_extra=None, **g):
    cache, path = Path(cache), Path(path)
    arrays, grids = {}, {}
    for n in ns:
        x, y = grid(n, **g)
        vals = np.stack([np.load(cache / str(n) / f"{i:03d}.npy") for i in range(len(x))])
        arrays[f"x_{n}"], arrays[f"y_{n}"] = x, y
        for j, c in enumerate(core.COUNTINGS):
            arrays[f"G_{c}_{n}"] = vals[:, :, j]
        grids[str(n)] = {"r": [float(math.exp(x[0])), float(math.exp(x[-1]))],
                         "muT": [float(math.exp(y[0])), float(math.exp(y[-1]))], "nx": len(x), "ny": len(y)}
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez(path.with_suffix(".npz"), **arrays)
    meta = {"ns": [int(n) for n in ns], "grids": grids, "countings": list(core.COUNTINGS),
            "stores": "G = (LC - LC0) / r on a grid even in log r and log mu*T",
            "core_sha256": code_hash()}
    if meta_extra:
        meta.update(meta_extra)
    path.with_suffix(".json").write_text(json.dumps(meta, indent=1))
    return meta


def build(path, ns, workers=2, meta_extra=None, cache=None, **g):
    cache = Path(cache) if cache else Path(path).parent / ".rows"
    build_rows(cache, ns, workers=workers, **g)
    return assemble(cache, path, ns, meta_extra, **g)


class Table:
    def __init__(self, path, step=1, check_code=True):
        path = Path(path)
        self.meta = json.loads(path.with_suffix(".json").read_text())
        if check_code and self.meta["core_sha256"] != code_hash():
            raise ValueError("this table was built from different solver code; rebuild it")
        z = np.load(path.with_suffix(".npz"))
        self.splines = {}
        self.box = {}
        for n in self.meta["ns"]:
            x, y = z[f"x_{n}"][::step], z[f"y_{n}"][::step]
            # a coarser table for the refinement check keeps its last node on the edge
            if x[-1] != z[f"x_{n}"][-1] or y[-1] != z[f"y_{n}"][-1]:
                raise ValueError("step must divide the grid so the edges stay nodes")
            self.box[n] = (x[0], x[-1], y[0], y[-1])
            for c in self.meta["countings"]:
                G = z[f"G_{c}_{n}"][::step, ::step]
                self.splines[(n, c)] = RectBivariateSpline(x, y, G, kx=3, ky=3, s=0)

    def lc_groups(self, r, mu_dt, n, counting="section3"):
        if counting not in core.COUNTINGS:
            raise ValueError(f"counting must be one of {core.COUNTINGS}, got {counting!r}")
        if n not in self.box:
            raise ValueError(f"no table for n = {n} slots; tables exist for {sorted(self.box)}")
        r = np.atleast_1d(np.asarray(r, dtype=float))
        mu_dt = np.atleast_1d(np.asarray(mu_dt, dtype=float))
        if np.any(~np.isfinite(r)) or np.any(r <= 0) or np.any(~np.isfinite(mu_dt)) or np.any(mu_dt <= 0):
            raise ValueError("r and mu*dt must be positive and finite")
        x, y = np.log(r), np.log(mu_dt * n)
        x0, x1, y0, y1 = self.box[n]
        # a little slack so a point given exactly on an edge isn't lost to rounding in exp and log
        eps = 1e-12
        if np.any(x < x0 - eps) or np.any(x > x1 + eps):
            raise ValueError(f"r outside the table, [{math.exp(x0):g}, {math.exp(x1):g}]")
        if np.any(y < y0 - eps) or np.any(y > y1 + eps):
            raise ValueError(f"mu*T outside the table, [{math.exp(y0):g}, {math.exp(y1):g}] for n = {n}")
        x, y = np.clip(x, x0, x1), np.clip(y, y0, y1)
        G = self.splines[(n, counting)].ev(x, y)
        m = n - 1 if counting == "section3" else n
        lc0 = (np.exp(m * np.log1p(-mu_dt)) - np.exp(-mu_dt * n)) / -np.expm1(-mu_dt * n)
        return lc0 + r * G

    def lc(self, sigma, delta, mu, dt, T, counting="section3"):
        """Arrays of sigma, delta and mu at one delay dt and horizon T."""
        n = core.slots(1.0, 1.0, 1e-300, dt, T)
        sigma, delta, mu = (np.asarray(v, dtype=float) for v in (sigma, delta, mu))
        for k, v in (("sigma", sigma), ("delta", delta), ("mu", mu)):
            if np.any(~np.isfinite(v)) or np.any(v <= 0):
                raise ValueError(f"{k} must be positive and finite")
        if np.any(mu * dt >= 1):
            raise ValueError("mu*dt must be below 1 (p. 1076)")
        return self.lc_groups(sigma * math.sqrt(dt) / delta, mu * dt, n, counting)
