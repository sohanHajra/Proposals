# Step 0 rules

Written 2026-11-28 at 11:58 CST, before I read any Step 0 data. The weekday recheck below was added at 12:15 CST, before I read any 2026-10-01 data. Both runs happened that afternoon. These rules were committed after the runs, so git alone can't show the order. I have tidied the wording since, but every measure, threshold and rule is as I wrote it then.

## Purpose

Measure r = σ√Δt/δ across crypto perpetuals, to see whether enough of them sit where the Moallemi and Sağlam closed form applies, r below 1/√(2π), about 0.40. This is a feasibility check only. No latency cost is computed and nothing here tests 02.

## Data

Tardis free files, Binance USDT margined futures, book_ticker, one UTC day. The first day is 2026-11-01. It becomes a 02 build day and is never a 02 test day.

Universe. Every USDT perpetual Tardis lists as available across the whole day, 758 symbols. No hand picking.

## Measures, per symbol

Exchange timestamps. Rows with bid at or above ask, or a price at or below zero, are dropped.

- δ. Time weighted mean quoted spread, ask minus bid, in price units. Also in ticks and in bps of the mid.
- Tick. The smallest positive gap between distinct bid prices seen that day. Inferred from the data, not taken from contract specs.
- σ for the day. Realized volatility of the mid in price units from changes in the last mid of each minute, summed over the day. A 5 minute version as a check.
- r at Δt of 1, 10, 50, 100, 250 and 500 ms, as σ·√(Δt / 86400 s) / δ. Moallemi and Sağlam scale daily volatility down the same way.
- A second check. The standard deviation of the mid change over each Δt, starting once a second, divided by δ.
- Activity. The number of book_ticker updates.

## Pass rule, set now

- A symbol is usable with at least 50,000 book_ticker updates on the day.
- Crypto alone is enough for the closed form arm if at least 15 usable symbols have r below 0.40 at every Δt above, and the r values in those cells span at least a factor of 10.
- Otherwise crypto alone is short for the closed form arm. The numerical arm can still run on every symbol, and equity books become the way to fill the range below 0.40.
- Reported whatever it shows. The thresholds don't change after the run.

## Weekday recheck, added 12:15 CST

2026-11-01 was a Sunday. The recheck day is 2026-10-01, a Thursday, the latest free first of month weekday. It also becomes a 02 build day. The universe is every USDT perpetual listed across all of that day, 742 symbols. Same code, same measures, same thresholds and pass rule. I report pass or fail and the same split by activity (at least 200,000 and at least 1,000,000 updates) as for the Sunday. If the weekday fails while the Sunday passed, I treat crypto alone as short for the closed form arm.
