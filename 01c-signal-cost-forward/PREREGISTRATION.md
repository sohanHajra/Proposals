# 01.c Signal Cost Forward, preregistration

A forward check of C1 from 01.b.

## Why this exists
01.b tested C1 on twelve days I hadn't opened, bought after the rules were committed. They were held out, but historical. All twelve had already happened when I wrote the rules, and nine come before the build day 2026-09-01. That is a weaker claim than a forward test, and I didn't say so clearly enough in 01.b.

This check fixes that one gap. The rules, code, threshold and pass rule are 01.b's, plus a few guards added after rereading the code, all fixed before any test day has happened. If C1 holds it is a forward replication of a simulated result on recorded data. If it fails, I report it next to 01.b and say the result didn't carry forward. It has its own folder so the released 01.b stays as it was.

## What I have seen when I write this
Everything in 01 and 01.b, including the 2026-12-03 checks in 01.b's notebook, and one run of the new code on the dev day 2026-09-01 (`BUILD_CHECKS.md`). My expectations for the buckets and the markout lean partly on that day. No test day exists yet.

## The claim
C1, unchanged from 01.b. On Binance USDT-M BTCUSDT perpetual, a taker acting on extreme top of book imbalance pays more the longer its order takes to reach the book.

## Test days
1. The lock time is the latest of three timestamps, the git commit adding this file, the OSF registration and the Zenodo record. All times are UTC.
2. The test days are the first 8 Wednesdays whose 00:00 UTC start is at least 24 hours after the lock time.
3. Wednesdays from 2026-12-21 to 2027-01-03 are skipped, keeping the days to ordinary trading weeks as 01.b's were.
4. Two reserves, the next two Wednesdays by the same rule, are listed at the same time. A reserve only replaces a day that is left out, in order, by the code. A reserve that is left out is replaced by the next one.
5. A day is left out, before any of its results exist, if Binance lists an incident on it, the seller shows a data notice for it, its download fails or its MD5 doesn't match, the 01.b gap rule drops it (gaps over 1 s adding up to more than 3600 s), or the book check finds a crossed or locked row. The code writes the reason down.
6. If both reserves are used and a day is still missing, I don't add more. The verdict rule for each count is below.

With a lock no later than 2026-12-08 00:00 UTC (2026-12-07 18:00 CST), the days are 2026-12-09, 2026-12-16, 2027-01-06, 2027-01-13, 2027-01-20, 2027-01-27, 2027-02-03 and 2027-02-10, reserves 2027-02-17 and 2027-02-24. A later lock shifts the list by the rule. Once all three timestamps exist, one more commit writes the lock time into `days.py`, with new dates if the lock lands later. A test checks the dates follow from the lock, and until it is written in the runner refuses every forward day.

## Data and cost
CryptoStruct Binance USDT-M BTCUSDT perpetual, the same seller and loader as the 01.b test days. 1 EUR per instrument day, so 8 EUR expected and 10 EUR at most with both reserves, paid by me. CryptoStruct writes each day file once after the day closes and doesn't revise it. Each day is bought once it shows up, within a few days of its date, and I check the checkout total before each purchase.

A second vendor check uses Tardis's free first of month files (book ticker, trades and five level snapshots), read by the same loader that matched 01 on 2026-09-01. The days are the first two first of month days whose 00:00 UTC start is at least 24 hours after the lock, outside the skip window above. With the planned lock that is 2027-02-01 and 2027-03-01, since 2027-01-01 falls in the skip window. They follow the same MD5 and lock rules and never enter the verdict.

## Frozen from 01.b
Everything not listed as a change is the 01 code at tag v0.1-signal-to-fill and the 01.b code at tag v0.1-signal-cost-confirm. The 01.b code is copied here as `s2fc`, checked against its tag byte for byte apart from the package name, with a test listing which files differ and which are new. The runner refuses any forward day if 01's code differs from its tag as code (comments and docstrings aside, since I corrected one docstring after the tag in bd3a4f8).

- Threshold |I| at or above 0.98630194, from the 01 dev day 2026-09-01.
- Decisions fire at the last top of book row per stamp at or above the threshold, side equal to the sign of I, at least 1 s apart, dropped within 60 s of a feed gap over 1 s or in the last 600 s of the day, then the start of data rule below.
- The fill is a lookup of the book at arrival. For an order arriving at t plus d, the code takes the last top of book row at or before t plus d and the worse levels of the latest five level snapshot. Nothing between t and t plus d is applied and the order never changes the book.
- Delays {1, 2, 5, 10, 25, 50, 100, 250, 500} ms, 1 ms baseline, cautious tie rule primary.
- 0.01 BTC, five level walk. Whatever five levels can't fill is priced at the last level used, as in 01.b.
- 5 minute block bootstrap, 2,000 resamples, seed 20261115, 95% percentile interval.
- Day cut 00:00 to 24:00 UTC on capture time, as fixed in the 01.b Deviation of 2026-11-23.

## Changes, all built on 2026-09-01 before the lock
1. Forward days, reserves and the two Tardis days in this folder's `days.py`. The runner refuses a day until the lock is written in, its UTC day has ended and its MD5 row is in `data/MANIFEST.md`, and refuses a reserve unless enough days before it were left out.
2. The frozen code checks, with their own tests.
3. Book check. Before C1, if any top of book row or five level row has best bid at or above best ask, the runner writes the counts and first rows, stops, and the day is left out and replaced by a reserve. None of the 22 days in 01 and 01.b had such a row, but nothing would have stopped one.
4. Start of data rule. A decision is dropped if t plus 1 ms is not strictly after the file's first five level snapshot, or t is before its first top of book row. Dropped counts are reported. I expect none or one a day.
5. The width penalty and the unfilled share next to C1 (below).
6. The verdict rule, with its own tests.
7. Bucket cutoffs and bucket decisions (secondary).
8. Net markout and full fills only (secondary).
9. The Tardis vendor days, run through the audit, the book check and C1 only (secondary).

Rerun through the new runner on 2026-09-01, C1 had to match the stored 01.b build result exactly before the lock. It did, all 122 numbers, slope 0.1028 bps per log ms on 16,794 decisions, with nothing dropped by the start of data rule. The Tardis copy of the same day through the new runner matched 01.b's stored Tardis build result the same way, all 122 numbers, with no crossed rows and nothing dropped.

## How the files come in
As in 01.b. When a day is bought its MD5, size and purchase date go into `data/MANIFEST.md` in a commit before the file is copied in, and it is used only if the MD5 matches. Days come in one at a time and every runner step runs once.

## C1 forward verdict (primary)
Per surviving day, the slope of walk ΔS(d) on log d over signal decisions with its interval, and the mean walk ΔS(500 ms).

With 8 surviving days, C1 holds forward if
1. the slope interval is above zero on at least 7 days and below zero on none,
2. the mean ΔS(500 ms) is at least 0.1 bps on at least 7 days, and
3. the mean slope across days is at least 0.047 bps per log ms, half the 01.b mean of 0.0935.

With exactly 7 days, all 7 must pass items 1 and 2, and item 3 is the same. With 6 or fewer there is no verdict, and the counts and mean slope are reported as underpowered. Anything else is a failure, reported as C1 not holding forward.

That is stricter than 01.b, one miss in eight against two in twelve, and item 3 asks for a size close to 01.b's, not just the sign. I also report, as description, whether the mean slope falls in 0.083 to 0.105, the 95% prediction interval for 8 new days from the twelve 01.b slopes.

## Why 8 days
The 01.b slopes ran 0.077 to 0.110, standard deviation 0.011 across days, much larger than the noise within a day, so the day count is what matters. `power.py` simulates the verdict with each day's slope drawn around a chosen mean with that spread.

| True mean slope | Chance C1 holds, 8 days |
|---|---|
| 0.0935, the 01.b mean | about 1.00 |
| 0.055 | 0.98 |
| 0.047 | 0.52 |
| 0.040 | 0.04 |
| 0 | 0.00 |

So 8 days find an effect near 01.b's size and mostly fail one less than half that size. With 7 days the chances barely move, and with the spread doubled the chance at 0.055 is 0.83. The simulation assumes forward days vary like 01.b's, which a changing market may not.

## Registered checks next to C1
Reported on every surviving day. None changes the verdict.

- Drift and arrival split of ΔS(500 ms). On all twelve 01.b days drift exceeded ΔS and arrival was slightly negative. If drift doesn't exceed ΔS on most days, I'll say the story behind C1 didn't carry forward, even if the verdict passes.
- Race rule. The arrival touch counts only if 1 ms later the opposite best price is unchanged and shows at least my size, otherwise the order walks the book as it stands then. A sensitivity, not a bound.
- Width penalty. The unfilled rest priced beyond the last level used by the width of the five level snapshot on that side (or one tick if zero). On the 01.b days this lowered the slope 3.5% to 5.6% and every day still passed. Not a bound, since a book empty past five levels could cost more.
- The share of decisions five levels can't fill, at each delay. On the 01.b days it was 27% to 43% at 1 ms.
- Tie rule flip, 15 minute blocks, and a shuffle placebo on the slope with seed 20261116.

## Secondary, these four and no others
- **Full fills only:** C1 on just the decisions five levels fill in full at every delay. This selects thicker books, so it isn't a correction. On the 01.b days it roughly halved the slope.
- **Signal strength buckets:** cutoffs are the 50th and 75th percentiles of |I| on the dev day, 0.78754637 and 0.94238796, computed once and read from a checksummed file. Weak runs up to 0.94238796, medium up to 0.98630194, strong is the C1 set, lower bounds included. Decisions fire by the C1 rule within each band, so buckets can overlap in time. I expect slopes ordered weak, medium, strong on at least 6 of 8 days. If not, I report the counts and don't explain them away.
- **Net value markout:** for strong decisions at 1 and 500 ms, gross markout at 1, 10 and 60 s after arrival is side times (mid then minus fill), in bps. Windows crossing a feed gap over 1 s or the file end are dropped and counted. Net is gross minus 10 bps of taker fees, ignoring exit spread and impact, which flatters the signal. I expect net below zero on every day, meaning C1 is a cost of waiting on a small predicted move, not a strategy. A positive day is reported and still not called one.
- **Tardis vendor days:** C1 by the same per day rule (slope interval above zero, mean ΔS(500 ms) at least 0.1 bps) on the two Tardis days. It passed on all twelve Tardis BTCUSDT first of month days in 01.b. I expect it to pass on both. A failure is reported as a vendor difference to look into, not as a C1 result, since these days have no CryptoStruct copy to compare against.

## Not in scope
C2, whose sign depends on which orders are kept, so it needs a new design. Other symbols, venues and order sizes. Full net profit. Observed fills, which need live trading. Queue rules and the passive double count.

## How the lock is evidenced
Three timestamps I can't change, all before the first test day. The git commit pushed to GitHub, a Zenodo record from a release made right after it, and an OSF registration of this file. Its SHA256 goes into the OSF registration and the release notes. The days follow the latest of the three.

## What this can and cannot show
It can show the C1 pattern, under the same frozen rules and code, on market days that hadn't happened when the rules were fixed. It can't show that a real order would pay this, since it is still a simulation on recorded data with no real race. The delays are imposed, not measured. The price of what five levels can't fill is an assumption. It covers one symbol, one venue and eight Wednesdays over about two months, with two days from a second vendor. It says nothing about whether the signal is worth trading, or about C2.

## Multiple testing
One primary statement on one asset. Everything else is description and never enters the verdict.

## Deviations
None yet. Any change after the lock goes here with its date, before the affected day's results exist.
