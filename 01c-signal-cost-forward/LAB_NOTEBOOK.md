# Lab notebook, 01.c

Dates are US Central.

## 2026-12-21, the first two test days bought

I bought the first two test days, 2026-12-09 and 2026-12-16, from CryptoStruct today, for 2.23 USD together. That is about twelve and five days after their dates. The preregistration says each day is bought within a few days of its date, so for 2026-12-09 that slipped. CryptoStruct writes each day file once after the day closes and doesn't revise it, so the files I got should be the ones I would have got on time, and nothing about the rules, code or days changed. I'm writing it here so the delay is on record before any result exists.

Both SHA256 values matched what CryptoStruct shows for the files. The MD5 rows went into `data/MANIFEST.md` in their own commit before the files were copied in.

Before running, I checked Binance's announcements for both days. Each day had a tick size change at 06:30 UTC for a list of other USDT-M contracts, and BTCUSDT was on neither list. I found no incident listed for BTCUSDT futures on either day, and CryptoStruct showed no data notice for either file.

### Limits and gaps
The incident check is a search of Binance's announcements, not a full status history. Results for both days follow in the next entry.

## 2026-12-21, test days 2026-12-09 and 2026-12-16 run

Both files matched their manifest MD5 and were converted, audited and run through the runner one unit at a time, each once. Both pass the gap rule with no gap over 1 s, and the book check found no crossed or locked row on either day.

The book check on 2026-12-09 was killed twice for running out of memory before it wrote anything. That day has about 80 million top of book rows, a little over twice the build day, and the 7 GB machine I had couldn't hold it. Nothing was written and nothing ran twice. I ran the remaining four units for both days, unchanged, at commit 103aa97 on a rented 32 GB machine, starting from the converted files and audit results already made here. The frozen code checks passed on that machine for every unit. Peak memory was about 7 GB on both days.

| Day | Decisions | Slope, bps per log ms (95% interval) | Mean ΔS(500 ms), bps (95% interval) |
|---|---|---|---|
| 2026-12-09 | 41,064 | 0.1154 (0.1131 to 0.1179) | 0.703 (0.690 to 0.718) |
| 2026-12-16 | 40,369 | 0.1131 (0.1112 to 0.1151) | 0.707 (0.695 to 0.720) |

Both days pass the per day rule, the slope interval above zero and the extra cost at 500 ms well over 0.1 bps. That is two of eight. There is no verdict yet. Both slopes are a little above every 01.b day (0.077 to 0.110) and above the 0.083 to 0.105 range I gave as description for the mean of eight new days. Two days say little about the mean, so I'm only noting it.

Registered checks. Drift exceeds ΔS(500 ms) on both days and arrival is slightly negative, as on all twelve 01.b days. With the width penalty the slope drops to 0.1076 and 0.1054 and both days still pass. Five levels can't fill 44% and 43% of decisions at 1 ms. Decisions dropped by the start of data rule were 0 on both days.

Secondary. Full fills only roughly halve the slope (0.068 and 0.069). The buckets come out ordered weak, medium, strong on both days. Net markout after 10 bps of fees is below zero at every horizon on both days.

### Limits and gaps
Two days of eight, so nothing here is a result yet. The two days ran on a different machine from the build day, with the same code and the same checks. Peak memory of about 7 GB means the remaining days will likely need the bigger machine too.
