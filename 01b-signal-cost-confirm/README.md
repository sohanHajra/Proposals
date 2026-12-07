# 01.b Signal Cost Confirm

A sequel to [01 From Signal to Fill](../01-signal-to-fill/). Two things in 01 looked real but weren't its main tests. A taker acting on top of book imbalance paid more the longer its order took to reach the book, and a fixed price passive order looked costlier at longer delays once the orders marketable on arrival were left out. 01.b checks both once, on twelve held out days, with the rules written first.

The twelve days are historical. They run from 2025-12-17 to 2026-11-18, so all of them come before the preregistration of 2026-11-22 and nine come before the 2026-09-01 build day. What held them out is that I bought the files after the rules were committed and committed their checksums before copying any in. The history shows when the files reached me. It can't show that I never saw those days' prices some other way. So this is a held out check on past days, not a forward test, and I should have said that more plainly from the start. A forward test of C1 on days that come after a new preregistration is [01.c Signal Cost Forward](../01c-signal-cost-forward/).

## Status

🟢 Released 2026-11-25, revisited 2026-11-26. C1 holds on all twelve held out days. C2 holds only among the passive orders I kept, with the ones marketable on arrival left out. If I keep every order instead, its cost falls below zero on 11<!--c:exp.lr.front.below--> of 12<!--c:exp.lr.days--> days under front, 12<!--c:exp.lr.random.below--> of 12<!--nc--> under random and 12<!--c:exp.lr.back.below--> of 12<!--nc--> under back, so I don't read C2 as a general effect of delay.

*Updated 2026-12-03. I rewrote the status, the bottom line and the opening after rereading the headlines against the results, and added the section on what could break C1. No number changed.*

- [Preregistration](PREREGISTRATION.md)
- [Lab notebook](LAB_NOTEBOOK.md)
- [Integrity log](INTEGRITY_LOG.md)

## Revisited 2026-11-26

I went back to C2 a day after release with two questions I'd left open. Both are exploratory and were run after release. Neither changes C1, C2 or the verdict. The details are in the notebook entries dated 2026-11-26.

- **How much of C2 with fees is fees.** Under front, fees are 66<!--c:exp.fs.front.share.min--> to 73<!--c:exp.fs.front.share.max--> percent of the 1<!--nc--> to 500<!--nc--> ms change on every test day. The bottom line below says that's because maker fills turn into taker crossings. That's my reading. I didn't measure it.
- **What if a faster trader takes the stale price.** I kept every passive order and treated any that arrived marketable as losing the race, so it crosses 10<!--nc--> s later instead. Cost then falls with delay, below zero on 11<!--c:exp.lr.front.below--> of 12<!--c:exp.lr.days--> days under front, 12<!--c:exp.lr.random.below--> of 12<!--nc--> under random and 12<!--c:exp.lr.back.below--> of 12<!--nc--> under back. A follow up split shows why. Those orders still beat the decision mid when they cross late, by 0.92<!--c:exp.lrs.mk500.max.abs--> to 1.54<!--c:exp.lrs.mk500.min.abs--> bps at 500<!--nc--> ms, because most of the move that made them marketable is still there. Every other order gets dearer with delay, as in C2.

So C2's sign rests on which orders are kept. I already said it describes the kept orders rather than a causal effect. This shows how much that matters. The split reuses the same twelve days, so it explains them and doesn't confirm anything new.

## Bottom line

C1 holds on the twelve held out CryptoStruct BTCUSDT days, under the rules I wrote before opening any of them. C2 holds only in a narrow sense.

- **C1 holds.** A taker acting on extreme imbalance pays more the longer its order takes. The slope interval is above zero on 12<!--c:test.c1.above--> of 12<!--nc--> days. Slopes run 0.077<!--c:test.c1.slope.min--> to 0.110<!--c:test.c1.slope.max--> bps per log ms, and the extra cost at 500<!--nc--> ms is 0.48<!--c:test.c1.dS500.min--> to 0.68<!--c:test.c1.dS500.max--> bps. All of it comes from the predicted move happening while the order waits. The book at arrival takes a hair back. So C1 is the cost of waiting on a signal that already knows something about the next move. It isn't a liquidity effect, since the book the order meets doesn't make it worse, and it isn't a trading edge. I haven't tested whether the signal makes money after fees, and the 5<!--nc--> bps base taker fee is several times this cost.
- **C2 holds only among the orders kept, and only just under back.** Among the passive orders kept, with the ones marketable on arrival left out, cost is higher at longer delays. Keep every order instead and the sign flips on most days, as the revisit above shows. Under front and random every day is above zero. Under back 11<!--c:test.c2.back.above--> days are, and 2026-02-18 covers zero. Back is the smallest effect on every day, and its intervals are probably a little too narrow.

C2 is small. From 1<!--nc--> ms to 500<!--nc--> ms it adds 0.021<!--c:chk.c2.scale.front.min--> to 0.090<!--c:chk.c2.scale.front.max--> bps under front and 0.009<!--c:chk.c2.scale.back.min--> to 0.028<!--c:chk.c2.scale.back.max--> bps under back, next to fees of 2<!--nc--> and 5<!--nc--> bps. Counting fees makes it bigger, not smaller, because a longer wait turns some maker fills into taker crossings. With fees the 1<!--nc--> to 500<!--nc--> ms cost is 0.063<!--c:chk.c2.feescale.front.min--> to 0.281<!--c:chk.c2.feescale.front.max--> bps under front and 0.002<!--c:chk.c2.feescale.back.min--> to 0.045<!--c:chk.c2.feescale.back.max--> bps under back, still well under a bp. It also describes these orders rather than a causal effect of delay, because which orders get left out depends on delay.

## Results on the test days

No day was left out by the gap rule, so all 12<!--c:chk.days--> test days count, and no C1 or C2 interval is below zero on any of them. The registered checks sit next to the main numbers.

| C1 version | Slope, bps per log ms | Extra cost at 500<!--nc--> ms, bps | Days above zero |
|---|---|---|---|
| Main | 0.077<!--c:chk.c1.walk.min--> to 0.110<!--c:chk.c1.walk.max--> | 0.48<!--c:chk.c1.walk.ds.min--> to 0.68<!--c:chk.c1.walk.ds.max--> | 12<!--c:chk.c1.walk.above--> |
| Race rule | 0.073<!--c:chk.c1.race.min--> to 0.103<!--c:chk.c1.race.max--> | 0.45<!--c:chk.c1.race.ds.min--> to 0.62<!--c:chk.c1.race.ds.max--> | 12<!--c:chk.c1.race.above--> |
| Other tie rule | 0.082<!--c:chk.c1.tie.min--> to 0.117<!--c:chk.c1.tie.max--> | 0.51<!--c:chk.c1.tie.ds.min--> to 0.71<!--c:chk.c1.tie.ds.max--> | 12<!--c:chk.c1.tie.above--> |

The race rule gives my order the touch only if it's still there 1<!--nc--> ms after arrival. It's a sensitivity, not a bound. It changes 9%<!--c:chk.c1.race.changed.min--> to 12%<!--c:chk.c1.race.changed.max--> of cells, 8.6%<!--c:chk.c1.race.worse.min--> to 11.7%<!--c:chk.c1.race.worse.max--> for the worse and 0.40%<!--c:chk.c1.race.better.min--> to 0.73%<!--c:chk.c1.race.better.max--> for the better, and takes a little off C1. The 15<!--nc--> minute blocks only change the intervals, and every day stays above zero. The fee check adds a flat 5<!--nc--> bps that cancels in ΔS, so it isn't a check on C1. It only moves the level, and mean S at 500<!--nc--> ms with fees is 5.54<!--c:chk.c1.fees.min--> to 5.75<!--c:chk.c1.fees.max--> bps. The C1 placebo covers zero on all 12<!--c:chk.c1.placebo--> days. It's read on the slope only. The level field next to it in the results files isn't recentred after the shuffle, so it doesn't mean anything as a placebo.

**Where the C1 cost comes from.** Drift is the mid moving while the order waits. Arrival is what the book adds or takes away when it gets there. Drift is larger than the whole ΔS on all 12<!--c:chk.c1.drift.above--> days.

| Day | ΔS at 500<!--nc--> ms, bps | Drift | Arrival |
|---|---|---|---|
| 2025-12-17 | 0.631<!--c:split.d20251217.ds--> | 0.654<!--c:split.d20251217.drift--> | -0.023<!--c:split.d20251217.arr--> |
| 2026-01-14 | 0.543<!--c:split.d20260114.ds--> | 0.564<!--c:split.d20260114.drift--> | -0.021<!--c:split.d20260114.arr--> |
| 2026-02-18 | 0.606<!--c:split.d20260218.ds--> | 0.635<!--c:split.d20260218.drift--> | -0.029<!--c:split.d20260218.arr--> |
| 2026-03-18 | 0.638<!--c:split.d20260318.ds--> | 0.658<!--c:split.d20260318.drift--> | -0.020<!--c:split.d20260318.arr--> |
| 2026-04-15 | 0.551<!--c:split.d20260415.ds--> | 0.565<!--c:split.d20260415.drift--> | -0.014<!--c:split.d20260415.arr--> |
| 2026-05-13 | 0.484<!--c:split.d20260513.ds--> | 0.496<!--c:split.d20260513.drift--> | -0.011<!--c:split.d20260513.arr--> |
| 2026-06-18 | 0.676<!--c:split.d20260618.ds--> | 0.693<!--c:split.d20260618.drift--> | -0.017<!--c:split.d20260618.arr--> |
| 2026-07-15 | 0.493<!--c:split.d20260715.ds--> | 0.509<!--c:split.d20260715.drift--> | -0.016<!--c:split.d20260715.arr--> |
| 2026-08-12 | 0.525<!--c:split.d20260812.ds--> | 0.537<!--c:split.d20260812.drift--> | -0.012<!--c:split.d20260812.arr--> |
| 2026-09-16 | 0.623<!--c:split.d20260916.ds--> | 0.637<!--c:split.d20260916.drift--> | -0.014<!--c:split.d20260916.arr--> |
| 2026-10-14 | 0.543<!--c:split.d20261014.ds--> | 0.556<!--c:split.d20261014.drift--> | -0.014<!--c:split.d20261014.arr--> |
| 2026-11-18 | 0.639<!--c:split.d20261118.ds--> | 0.656<!--c:split.d20261118.drift--> | -0.017<!--c:split.d20261118.arr--> |

| C2 | Front | Random | Back |
|---|---|---|---|
| Days above zero, main | 12<!--c:chk.c2.main.front--> | 12<!--c:chk.c2.main.random--> | 11<!--c:chk.c2.main.back--> |
| Days above zero, with fees | 12<!--c:chk.c2.fees.front--> | 12<!--c:chk.c2.fees.random--> | 11<!--c:chk.c2.fees.back--> |
| Days above zero, other tie rule | 12<!--c:chk.c2.tie.front--> | 12<!--c:chk.c2.tie.random--> | 11<!--c:chk.c2.tie.back--> |
| Days above zero, 15<!--nc--> minute blocks | 12<!--c:chk.c2.b15.front--> | 12<!--c:chk.c2.b15.random--> | 11<!--c:chk.c2.b15.back--> |
| Placebo covers zero | 12<!--c:chk.c2.plac.front--> | 12<!--c:chk.c2.plac.random--> | 10<!--c:chk.c2.plac.back--> |

The other tie rule gives exactly the main numbers on 10<!--c:chk.c2.tie.same--> of 12<!--nc--> days, because random decisions fall between whole milliseconds and rarely tie with the book. So its row isn't much of a check on C2. The two placebo misses under back sit on opposite sides of zero. On the build day the placebo already missed too often under back, so I can't read much into them. The notebook has a rough, exploratory look at how much that matters. With fees the back day that covers zero is 2026-08-12, not 2026-02-18. So which day slips under back depends on the check, which is another sign back sits right at the edge.

## What could break C1, and what I checked

- Tie order. When a trade and a book update share a millisecond, which one goes first is my choice. Under the other tie rule the extra cost at 500 ms is 0.51<!--c:chk.c1.tie.ds.min--> to 0.71<!--c:chk.c1.tie.ds.max--> bps, above zero on 12<!--c:chk.c1.tie.above--> days.
- No race for the touch. The race rule gives 0.45<!--c:chk.c1.race.ds.min--> to 0.62<!--c:chk.c1.race.ds.max--> bps, above zero on 12<!--c:chk.c1.race.above--> days. It's still a sensitivity and not a real race.
- The vendor. On the 2026-09-01 build day the C1 slope is 0.103<!--c:build.cs.c1.slope--> on the CryptoStruct copy and 0.104<!--c:build.tz.c1.slope--> on Tardis, even though CryptoStruct has 20,467<!--c:load.extra.cs--> trades Tardis doesn't, mostly in three bursts of about a second. The Tardis first of month days pass C1 on 12<!--c:sec.tz.c1--> of 12<!--c:sec.tz.days-->.
- Placebo. Shuffling the delay labels gives a C1 slope interval that covers zero on all 12<!--c:chk.c1.placebo--> days.

What I haven't checked. I compared the vendors on one day and only through the slope, so I don't know how their differences change which signals fire or when. Queue position is modelled under three rules, not observed. That matters little for C1, which is a taker, and a lot for C2.

## Secondary days

None of these is in the verdict. Each source and each CryptoStruct day is reported on its own. A 1<!--nc--> means the day passes that claim's day rule.

| CryptoStruct day | C1 | C2 front | C2 random | C2 back |
|---|---|---|---|---|
| 2026-07-06, stress day | 1<!--c:sec.cs.0706.c1--> | 1<!--c:sec.cs.0706.front--> | 1<!--c:sec.cs.0706.random--> | 1<!--c:sec.cs.0706.back--> |
| 2026-11-13 | 1<!--c:sec.cs.1113.c1--> | 1<!--c:sec.cs.1113.front--> | 1<!--c:sec.cs.1113.random--> | 1<!--c:sec.cs.1113.back--> |
| 2026-11-14, Saturday | 1<!--c:sec.cs.1114.c1--> | 1<!--c:sec.cs.1114.front--> | 1<!--c:sec.cs.1114.random--> | 0<!--c:sec.cs.1114.back--> |
| 2026-11-15, Sunday | 1<!--c:sec.cs.1115.c1--> | 1<!--c:sec.cs.1115.front--> | 1<!--c:sec.cs.1115.random--> | 0<!--c:sec.cs.1115.back--> |

| Source | Days | C1 | C2 front | C2 random | C2 back |
|---|---|---|---|---|---|
| Tardis BTCUSDT, first of month | 12<!--c:sec.tz.days--> | 12<!--c:sec.tz.c1--> | 12<!--c:sec.tz.front--> | 11<!--c:sec.tz.random--> | 10<!--c:sec.tz.back--> |
| Tardis ETHUSDT, first of month | 12<!--c:sec.eth.days--> | 12<!--c:sec.eth.c1--> | 12<!--c:sec.eth.front--> | 11<!--c:sec.eth.random--> | 10<!--c:sec.eth.back--> |
| Bybit BTCUSDT, on the twelve test dates | 12<!--c:sec.by.days--> | 12<!--c:sec.by.c1--> | 10<!--c:sec.by.front--> | 5<!--c:sec.by.random--> | 5<!--c:sec.by.back--> |
| Bybit, frozen Binance threshold | 12<!--c:sec.by.days--> | 12<!--c:sec.by.frozen.holds--> | doesn't apply | doesn't apply | doesn't apply |

C1's day rule passes on all 40<!--c:sec.c1.holds--> secondary days. Bybit's slopes are 0.039<!--c:sec.by.c1.min--> to 0.060<!--c:sec.by.c1.max--> under its own threshold and 0.047<!--c:sec.by.frozen.min--> to 0.065<!--c:sec.by.frozen.max--> under the frozen one, higher on all 12<!--c:sec.by.frozen.higher--> days. So the threshold change I made after seeing Bybit's build day made Bybit's C1 smaller, not bigger. No C2 slope estimate is below zero on any secondary day, but C2 thins out under back, and on Bybit most intervals cover zero under random and back. C2 uses random decisions, so Bybit's threshold doesn't touch it. Bybit's book moves in steps of about 100<!--nc--> ms and its placebo was already off. Across all secondary days 7<!--c:sec.plac.miss--> of 160<!--c:sec.plac.n--> placebo intervals miss zero. They all reuse one seed, so they aren't 160<!--c:sec.plac.n--> separate draws and I don't compare the count with chance.

## Limits

- The verdict is one venue, one symbol and one day a month for a year.
- The replay still has no real race for the touch. The race rule is a sensitivity, not a bound.
- C1 is the cost of waiting on a signal that already predicts the move. It says nothing about weaker signals.
- C2 is a description of the orders kept, not a causal effect, and it is small.
- On the build day check the C2 placebo was off under back on CryptoStruct and under every rule on Bybit, so it can't back C2 there. My guess at the cause is the 5<!--nc--> minute block interval running a little narrow on those arrays, which would also make the back intervals on the test days a little too narrow. I haven't fixed that yet.
- On Bybit, C2 passes on 10<!--c:sec.by.front--> days under front but only 5<!--c:sec.by.random--> under random and 5<!--c:sec.by.back--> under back, out of 12<!--c:sec.by.days-->.
- The test days are past days held out by when I bought the files, not days after the rules. The forward test of C1 is [01.c](../01c-signal-cost-forward/).
- Bybit's book changes about every 100<!--nc--> ms, so it says little about delays below that.
- I changed Bybit's threshold after seeing its build day. Both versions ran on every test day.

The preregistration and the notebook list the rest.

## How to rerun

From this folder, `make env` builds the pinned Python setup from 01 that this reuses, `make test` runs the tests and `make verify` checks every number here against its results file. A listed day reruns one step at a time with `make next SRC=cryptostruct SYM=BTCUSDT DAY=2026-01-14`, and `make status` with the same three settings shows where it is. The runner won't overwrite a step that already has a results file, and every listed day's results are committed, so move that day's folder under results/test aside first. 

**Getting the data:** The raw files aren't redistributed here. [data/MANIFEST.md](data/MANIFEST.md) lists every file with its source and checksum. The CryptoStruct days are bought from CryptoStruct (the twelve test days and the build day cost EUR 13 in total), the Tardis days are Tardis's free first of month CSVs, and the Bybit days are Bybit's free files at public.bybit.com.

Dates in the notes are US Central. Commit times on GitHub are UTC.
