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

## 2026-12-21, side check on 2026-12-16 trades against Crypto LOB Stream

This is a side check and not part of any verdict. Crypto LOB Stream (Kalu 2026, Hugging Face, DOI 10.57967/hf/12530) is a free recording of Binance USDT-M BTCUSDT among other markets. Its book comes in 100 ms batches with no top of book stream, so it can't stand in for the CryptoStruct file below 100 ms, and it has no perp file for 2026-12-09. Its trades for 2026-12-16 are a second, independent recording of the same day, so I compared them with mine. Before running anything I wrote down how. I'd join on trade id within the UTC day by exchange time and call it good agreement if every matched share was at least 99.9%.

Every one of the 8,114,335 CryptoStruct trades has a match by id, and every match agrees exactly on exchange time, price, size and side. Crypto LOB Stream has 760 more rows, and their ids are exactly the 760 missing from the CryptoStruct id sequence. All 760 have price 0 and size 0, so they are placeholder messages with no trade in them. They aren't in the raw CryptoStruct file either. Crypto LOB Stream receives each trade 114.9 ms after CryptoStruct's capture time at the median (351.2 ms at p99), which fits a recorder further from the exchange.

### Limits and gaps
Trades only and one day. The book wasn't compared, since the 100 ms batches can't be matched against a stream that sends every change. The data stays out of the repo under its CC BY-NC-SA licence.

Source. Kalu, Goodness Chibueze (2026). Crypto LOB Stream: daily multi-exchange order-book and trade data. Hugging Face. https://doi.org/10.57967/hf/12530. File v2/trades/binance_futures/BTCUSDT/2026-12-16.parquet at revision 767b5b403bcf5dac898a976ecc59ff4818eb79d6, SHA256 b741a62b65478223a4b6bf38ba74be31c3ef4b84d0204df6e2a3d7b0690008cd. Licence CC BY-NC-SA 4.0. Market data from Binance.
