"""Bucket cutoffs for 01.c, computed once on the 01 dev day.

Same rows and the same function that gave the 01 signal threshold (s2f.signals.threshold on the
book from s2f.passive.prep_day). The 90th percentile is recomputed only as a check that it gives
back the stored 0.98630194.
"""
import hashlib, json, subprocess, sys
from pathlib import Path
import numpy as np
from s2f.passive import prep_day
from s2f.signals import threshold, frozen_threshold, last_row_per_stamp, imbalance

DAY = "2026-09-01"
book, tr, S = prep_day(DAY)
q50 = threshold(book, 0.5); q75 = threshold(book, 0.75); q90 = threshold(book, 0.9)
stored = frozen_threshold()
r = last_row_per_stamp(book.ts)
a = np.abs(imbalance(book.bid_qty[r], book.ask_qty[r]))
repo = Path(__file__).resolve().parents[3] / "Proposals"
head = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
out = dict(day=DAY, source="tardis", symbol="BTCUSDT",
           rows="last top of book row per exchange stamp, as in 01",
           function="s2f.signals.threshold(book, q) = numpy.quantile(|I|, q), default numpy method",
           q50_abs_imbalance=q50, q75_abs_imbalance=q75,
           q90_recomputed=q90, q90_stored=stored, q90_matches_stored=bool(q90 == stored),
           n_rows=int(len(a)),
           share_rows_in_weak=float(((a >= q50) & (a < q75)).mean()),
           share_rows_in_medium=float(((a >= q75) & (a < stored)).mean()),
           share_rows_in_strong=float((a >= stored).mean()),
           proposals_head=head, python=sys.version.split()[0], numpy=np.__version__)
p = Path(__file__).with_name("cutoffs_dev_2026-09-01.json")
p.write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(out, indent=1))
print("sha256", hashlib.sha256(p.read_bytes()).hexdigest())
