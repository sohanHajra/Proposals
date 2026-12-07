# Bucket cutoffs for 01.c, computed once

Computed 2026-12-03 about 15:50 CST, once, on the Tardis Binance USDT-M BTCUSDT dev day 2026-09-01. Same rows and same function as the 01 signal threshold, run with the 01 Python setup.

Command, from 01-signal-to-fill
    PYTHONPATH=src .venv/bin/python ../01c-signal-cost-forward/bucket_cutoffs/compute_cutoffs.py

The script is kept exactly as it ran, so its SHA256 below still matches. It finds the repo by a path from the folder I drafted 01.c in, so that one line needs changing to run it from here.

What it does: loads the day with s2f.passive.prep_day, keeps the last top of book row per exchange stamp, and calls s2f.signals.threshold(book, q) for q = 0.5, 0.75 and 0.9. The 0.9 value is only a check that the rows are the same ones that gave the stored 01 threshold, and it matches to every digit.

| Value | Result |
|---|---|
| 50th percentile of abs(I) | 0.7875463687077255 |
| 75th percentile of abs(I) | 0.9423879649950715 |
| 90th percentile, recomputed | 0.9863019382810347 |
| 90th percentile, stored in 01 | 0.9863019382810347 |
| Rows | 11,217,703 |
| Share of rows in weak, medium, strong | 25.0%, 15.0%, 10.0% |

Code and data state when it ran
- Proposals HEAD: 93338f4c311ecdb483b6aa06ca8faefe20c55974. The 01 folder had no local changes and 01-signal-to-fill/src equals tag v0.1-signal-to-fill. (Other folders had unrelated work in progress, which this run doesn't read.)
- Python 3.12.16, numpy 2.5.4

SHA256
| File | SHA256 |
|---|---|
| cutoffs_dev_2026-09-01.json | e20894d48f9c1ab077df31239f85eff395d9aed5e9a2958a74e2bfcdb8f50a1a |
| compute_cutoffs.py | 6b0afeb0e178eaf35cb45d1bbe44a1758b4894af3c9ffff3d5bd56d81fd62377 |
| 01-signal-to-fill/src/s2f/signals.py | cf824ecefa76babaa32872d8016d0bd9bde8ab726d84bdaad9e479c3e4618f46 |
| binance-futures_book_ticker_2026-09-01_BTCUSDT.csv.gz | 338c5940b660aa20fbd6ff3da5b5bb48fee4f5b5a52d08113ab4433252ac5a5d |
| binance-futures_book_snapshot_5_2026-09-01_BTCUSDT.csv.gz | 2030f5cf85548a25d2eadf80805ffcb8e6f6b85017259a9b6f3dcb9aea3e41fd |
| binance-futures_trades_2026-09-01_BTCUSDT.csv.gz | 2686d38f10b30df1dd0d3058fe0efda5fc89e6f427b57d1e3c231ceda3ee4430 |

The trades and snapshot files are read by prep_day but don't enter the cutoffs. Only the top of book file does. The json is in results/build/ and the runner reads it from there, the same way 01 reads its stored threshold. Nothing recomputes it.
