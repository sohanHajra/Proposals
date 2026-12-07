"""Signal strength buckets (secondary, PREREGISTRATION.md). Never enters the verdict.

Cutoffs are read from results/build/cutoffs_dev_2026-09-01.json, computed once on 2026-12-03 on the
Tardis dev day with 01's own threshold function. Nothing recomputes them.
  weak     |I| from q50 up to q75
  medium   |I| from q75 up to the frozen threshold
  strong   |I| at or above the frozen threshold, which is exactly the C1 set
Each lower bound is included and each upper bound left out. Decisions in a bucket fire by the C1
rule applied within that band (last top of book row per stamp, side the sign of I, at least 1 s
apart within the bucket, the same gap and end of day drops), then the start of data rule.
For each bucket, the walk slope and mean walk dS(500 ms) with the same bootstrap as C1.

Run through s2fc.run as the buckets unit, on the dev day to build it and on each forward day.
"""
import hashlib
import json

import numpy as np

from .paths import ROOT
from s2f.signals import last_row_per_stamp, imbalance, first_per_gap, drop_near_gaps, frozen_threshold
from s2f.taker import DELAYS_MS
from s2f.taker_followups import taker_arrays
from .unfilled import line
from .rules import data_start_keep

CUTOFFS = ROOT / "results" / "build" / "cutoffs_dev_2026-09-01.json"
CUTOFFS_SHA256 = "e20894d48f9c1ab077df31239f85eff395d9aed5e9a2958a74e2bfcdb8f50a1a"
NAMES = ("weak", "medium", "strong")


def cutoffs():
    """(q50, q75, threshold) from the stored files. Fails loudly if the file changed."""
    b = CUTOFFS.read_bytes()
    if hashlib.sha256(b).hexdigest() != CUTOFFS_SHA256:
        raise ValueError(f"{CUTOFFS} does not match its recorded SHA256")
    d = json.loads(b)
    thr = frozen_threshold()
    if d["q90_stored"] != thr:
        raise ValueError("the cutoffs file was not made against the frozen threshold")
    return d["q50_abs_imbalance"], d["q75_abs_imbalance"], thr


def band_decisions(book, lo, hi=None):
    """C1's decision rule (s2f.signals.make_signal_decisions) on the band lo <= |I| < hi.
    With hi None it is make_signal_decisions exactly (tests/test_buckets.py)."""
    r = last_row_per_stamp(book.ts)
    I = imbalance(book.bid_qty[r], book.ask_qty[r])
    a = np.abs(I)
    inb = (a >= lo) & (I != 0)
    if hi is not None:
        inb &= a < hi
    hit = r[inb]
    pick = first_per_gap(book.ts[hit])
    rows = hit[pick]
    t = book.ts[rows].astype(np.int64)
    side = np.sign(imbalance(book.bid_qty[rows], book.ask_qty[rows])).astype(int)
    keep, ngaps = drop_near_gaps(book, t)
    return t[keep], side[keep], ngaps


def run(book, S, qty):
    q50, q75, thr = cutoffs()
    bands = dict(weak=(q50, q75), medium=(q75, thr), strong=(thr, None))
    out = dict(cutoffs=dict(q50=q50, q75=q75, threshold=thr))
    for nm in NAMES:
        t, side, _ = band_decisions(book, *bands[nm])
        keep = data_start_keep(book, S, t)
        t, side = t[keep], side[keep]
        a = taker_arrays(book, S, t, side, True, qty)
        o = line(a["S_walk"], t)
        o.pop("day_rules")
        o.update(n_decisions=int(len(t)), dropped_start_of_data=int((~keep).sum()),
                 mean_S_by_delay_ms={int(d): float(a["S_walk"][:, j].mean()) for j, d in enumerate(DELAYS_MS)},
                 share_not_filled_by_five_levels_by_delay_ms={int(d): float(a["flag_walk"][:, j].mean()) for j, d in enumerate(DELAYS_MS)})
        out[nm] = o
    s = [out[nm]["slope_bps_per_logms"]["est"] for nm in NAMES]
    out["ordered_weak_medium_strong"] = bool(s[0] < s[1] < s[2])
    return out

