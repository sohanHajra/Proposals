# 01.c Signal Cost Forward

A forward check of C1 from 01.b.

[01](../01-signal-to-fill/) found that a taker acting on top of book imbalance pays more the longer its order takes to reach the book. [01.b](../01b-signal-cost-confirm/) checked that on twelve held out days and it held on all twelve. But those days had already happened when I wrote the 01.b rules, so 01.b is a held out check on past days, not a forward test. 01.c is the forward test. Same claim, same code, same threshold, on eight Wednesdays that come after the rules are timestamped.

It has its own folder only so the released 01.b stays exactly as it was. It isn't a new proposal.

## Status

🟡 Preregistered and locked. The lock is 2026-12-07 06:34:58 UTC, the latest of the commit, the [Zenodo record](https://doi.org/10.5281/zenodo.24917388) and the [OSF registration](https://doi.org/10.17605/OSF.IO/9MHTU), which both hold the same `PREREGISTRATION.md` (SHA256 `f9e12115cc0252b2aa0b0e614e93daf90691c68589774ff0f50a4f3930fa660a`). Two of eight test days are in, 2026-12-09 and 2026-12-16, and C1 holds on both by the per day rule. No verdict until all eight are run. Updated 2026-12-21. The code is built and checked on the dev day 2026-09-01, where C1 through the new runner gives 01.b's build result to every digit.

- [Preregistration](PREREGISTRATION.md)
- [Build day checks](BUILD_CHECKS.md)
- [Lab notebook](LAB_NOTEBOOK.md)
- Integrity log, from the first entry

## What is tested

C1 from 01.b, unchanged. On Binance USDT-M BTCUSDT perpetual, a taker acting on extreme imbalance pays more the longer its order takes. It holds forward if the slope interval is above zero on at least 7 of 8 days and below zero on none, the extra cost at 500 ms is at least 0.1 bps on at least 7 of 8 days, and the mean slope is at least half the 01.b mean. If only 7 days survive, all 7 have to pass. With 6<!--nc--> or fewer there is no verdict. The preregistration has the full rule and why it's a little stricter than 01.b.

The fill is a lookup of the recorded book at arrival. For an order that arrives at t plus d, the code takes the last top of book row at or before that time and the five level snapshot behind it. Nothing in between is applied and the order never moves the book.

Next to C1 on every day I report how often five levels can't fill the order, at each delay, and C1 again with the part they can't fill priced further out by the width of the five levels. When I measured this on the 01.b days it moved the slope by a few percent, so the main pricing stays as it was in 01.b. A day with a crossed book stops the run and is written down, and decisions that fire before the file's first five level snapshot are dropped and counted.

Four secondary results ride along on the same files. One keeps only the decisions five levels fill in full, which leans toward thicker books. One asks whether the cost of waiting grows with signal strength, using weak, medium and strong imbalance buckets cut on the 01 dev day. The third keeps the net value of the signal after fees apart from the cost of waiting, because those two get mixed up easily. The fourth reruns C1 on two free Tardis first of month days from a second vendor. With the planned lock those are 2027-02-01 and 2027-03-01. None of the four enters the verdict.

## Test days

The first eight Wednesdays starting at least 24<!--nc--> hours after the lock, skipping the two year end holiday Wednesdays. With the lock written into `days.py`, those are 2026-12-09, 2026-12-16, 2027-01-06, 2027-01-13, 2027-01-20, 2027-01-27, 2027-02-03 and 2027-02-10, with reserves 2027-02-17 and 2027-02-24. The Tardis vendor days are 2027-02-01 and 2027-03-01.

## Getting the data

The raw files aren't redistributed here. Each test day is one CryptoStruct Binance USDT-M BTCUSDT day at 1<!--nc--> EUR, bought after the day closes, and `data/MANIFEST.md` lists each file with its checksum and purchase date. The whole check costs 8<!--nc--> to 10<!--nc--> EUR. The two Tardis days are Tardis's free first of month files, listed the same way.

A side check outside any verdict compares the 2026-12-16 trades with Crypto LOB Stream (Kalu 2026, Hugging Face, https://doi.org/10.57967/hf/12530, CC BY-NC-SA 4.0, market data from Binance). The file and revision used are in the lab notebook.

## How to rerun

From this folder, `make env` builds the pinned Python setup from 01 and `make test` runs the tests. `make build_day` and `make identity` redo the dev day check against 01.b. `make next DAY=...` runs one step of one listed day. The 01.b code is copied into `src/s2fc`, and a test lists exactly which of its files differ from the 01.b tag. The runner refuses a day that hasn't finished, a day whose checksum isn't in the manifest, and any day if the 01 code differs from its tag in anything but docstrings and comments.

Dates in the notes are US Central. Commit times on GitHub are UTC.
