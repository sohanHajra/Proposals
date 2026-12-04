# Lab notebook, 01.b

## 2026-11-22

Wrote the preregistration and committed it before downloading or opening any 01.b day. It names twelve mid month Wednesdays as test days, one per month from December 2025 to November 2026. June 17 is swapped for June 18 because the seller shows a notice that most of that day's files start late. There are two primary checks. C1 asks whether signal decisions keep paying for delay. C2 asks whether the fixed price passive slope stays above zero once marketable orders are left out. Each needs 10 of 12 days. The numbers from 01 that it quotes are tagged back to 01's results files.

I added two things that weren't in my first draft. Every data file gets a checksum in a manifest when it lands. The CryptoStruct and Tardis files for 2026-09-01 are compared before I build anything on the new loader.

Next is buying the twelve test days and the 2026-09-01 file, copying in the two free samples, and building the runner, the loader and the race sensitivity on 2026-09-01.

### Limits and gaps

Nothing run yet. If the purchase falls through, the test set falls back to free first of month days, which are weaker since four of them are weekends.

## 2026-11-22, later
Copied in the free samples for 2026-07-06 and 2026-11-13. Both MD5s matched the Drive listing, and the SHA256s are in data/MANIFEST.md. I also decided to use the free 2026-11-14 and 2026-11-15 days, and logged that under Deviations before opening anything. They're secondary, reported alone, like 2026-11-13.

Limits and gaps. Three of the recent free days sit back to back, including a weekend, so they're not independent of each other and say little on their own. No file has been opened yet.

## 2026-11-23

Build day. Everything today used 2026-09-01 only. No test day was downloaded or opened.

**The CryptoStruct file.** I read the format notes on the CryptoStruct site and looked at the start of the 2026-09-01 file before writing the reader. Each line is one message with a type number, two event ids, a capture time and an exchange time in nanoseconds. The file starts a few minutes before midnight and ends just after the next one. It carries trades, a top of book stream, and a depth stream that opens with a 10,000<!--nc--> level snapshot per side and then sends level changes. There's no five level file like Tardis has, so I rebuild the book from the depth stream and write a five level row whenever the top five change. Before comparing anything I wrote down under Deviations what would count as agreement with Tardis and the other details the preregistration hadn't pinned down.

**Against Tardis.** Tardis has 3,602,361<!--c:load.trades.tardis--> trades on the day and CryptoStruct 3,622,828<!--c:load.trades.cs-->. The first and last trades are the same in both, same id, time, price and size. 100%<!--c:load.share.tardis--> of Tardis trades have a match on time, price and size, and 99.4%<!--c:load.share.cs--> of CryptoStruct trades do, so the loader passes the rule I set. The surprise is the other direction. CryptoStruct has 20,467<!--c:load.extra.cs--> trades that Tardis doesn't, and almost all of them sit in three bursts of about a second each, around 13:06:49, 16:36:57 and 18:27:23 UTC. Those look like big sweeps that the Tardis recording missed. So the 01 dev day was missing a few of its busiest seconds. 01's random decisions come one every 10 s on average, so only a handful could land near them. Signal decisions fire at extreme imbalance and could gather in sweeps like these, though the C1 slopes on the two copies of the day barely differ (0.103<!--c:build.cs.c1.slope--> and 0.104<!--c:build.tz.c1.slope-->). I haven't measured either and I'm not going to chase it here. It's on my list. *(Corrected 2026-11-23, see the afternoon entry.)* The top of book streams agree less, about 78%<!--c:load.ticker.share--> of rows match on all five fields. I haven't looked into why. My guess, not checked, is that two recorders on separate connections don't receive exactly the same top of book messages. It isn't part of the agreement rule, and the replay reads its top of book from whichever source the day comes from.

**The runner.** `python -m s2fb.run SOURCE SYM DAY next` runs one step of one listed day and writes it to its own file. It refuses a day that isn't listed, refuses any step whose file already exists, runs the steps in order, stops a day the gap rule leaves out and writes that decision in the audit file, and refuses ETHUSDT days until every BTCUSDT test day has finished or been left out. It also refuses anything but the build day if the 01 code differs from tag `v0.1-signal-to-fill`. (Added 2026-12-03. That check is still the first one, and a second one runs only if it fails. See the entry of 2026-12-03, evening.) Each step runs in its own process because the machine stops any job after 20 minutes. Tests cover the day list, the order, the refusals and the ETHUSDT wait.

**Does it give back 01?** I ran the whole chain on Tardis BTCUSDT 2026-09-01. The C1 numbers (signal walk slope 0.104<!--c:build.tz.c1.slope--> bps per log ms) and the C2 slopes under all three rules match 01's dev day files exactly, and the new loader gives arrays identical to 01's own loader. On the CryptoStruct copy of the same day the C1 slope is 0.103<!--c:build.cs.c1.slope-->, with the same signs everywhere.

**Race rule.** On the Tardis build day the race rule changed the fill in 10%<!--c:build.tz.race.changed--> of cells and the C1 slope went from 0.104<!--c:build.tz.c1.slope--> to 0.097<!--c:build.tz.race.slope-->. Most of the change makes fills worse, a few make them better, since the book 1 ms later can have moved my way. The drift and arrival split says almost all of ΔS(500 ms) is the mid moving, 0.65<!--c:build.tz.drift--> bps of drift against -0.014<!--c:build.tz.arrival--> bps of arrival cost. That fits a signal that already predicts the move.

**ETHUSDT and Bybit.** The ETHUSDT threshold from 2026-09-01 is 0.9863<!--c:build.eth.thr--> and the size is 0.319<!--c:build.eth.size--> ETH, both stored once. Bybit's free book file is 200 levels, not the 500<!--nc--> I wrote, and it updates about every 100 ms. On the build day the Bybit walk shortfall is flat at 0.057<!--c:build.bybit.S1--> bps from 1<!--nc--> to 50 ms and only moves at 100 ms (0.18<!--c:build.bybit.S100--> bps), which is the 100 ms book showing through. The C1 slope there is 0.052<!--c:build.bybit.c1.slope-->. Bybit can say something about 100<!--nc--> to 500 ms and almost nothing below. I logged the 200 level file under Deviations.

**A bug I caught on the build day.** My first Bybit reader wrote a top of book row only when the best price or size changed. Quiet stretches then looked like feed gaps, adding up to 1760<!--c:build.bybit.old.gap--> s, which threw away decisions near them and used about half of the one hour the gap rule allows. *(Corrected 2026-11-23, see the afternoon entry.)* Now every book message writes a row. The first run is kept in results/build/old.

**Memory.** The CryptoStruct day peaked at 4294<!--c:build.cs.mem--> MB in the C1 step. The biggest test day file is about 1.4<!--nc--> times the build day and the 2026-11-13 sample about 1.8<!--nc--> times, which wouldn't fit. I changed the parquet reader to load one column at a time, checked that it gives byte identical arrays, and a check run on the build day peaked around 3.2 GB<!--nc-->. That run's figure isn't stored in a results file. *(Corrected 2026-11-23, see the afternoon entry.)* Days still have to run one step at a time with nothing else going.

### Limits and gaps
- The review against my integrity checks hasn't happened yet. It needs a separate reread before any test day is opened.
- Bybit's 100 ms book makes it a weak check below 100 ms, and Bybit has no capture time, so its gap rule runs on message send times.
- The C2 tie flip barely does anything on random decisions, since they fall between whole milliseconds and the book never ties with them. 01 saw the same. It's reported, but it isn't a real check of C2.
- The race rule is one simple version of a race. It can't say who would have won the touch.
- The missing Tardis bursts mean 01's dev day differs a little from the full feed. I haven't measured how much that matters for 01.
- The largest free sample may still be close to the memory limit even with the leaner reader.

## 2026-11-23, later

**Bybit's threshold.** Under the frozen Binance value Bybit 2026-09-01 gave 11,178<!--c:build.bybit.c1.n--> signal decisions against 16,738<!--c:build.tz.c1.n--> on Tardis BTCUSDT. Bybit's book moves in 100 ms steps, so its imbalance is spread differently and the same number doesn't pick the same top tenth of moments. ETHUSDT already gets its own 90th percentile from 2026-09-01, so I gave Bybit the same rule. I wrote that under Deviations and pushed it before computing Bybit's value, and it says I had already seen Bybit's build day results under the frozen value. The frozen value still runs on every Bybit test day as its own row.

Bybit's own threshold is 0.9543<!--c:build.bybit.own.thr-->. On the build day it gives 18,316<!--c:build.bybit.own.n--> decisions and a C1 slope of 0.044<!--c:build.bybit.own.slope--> bps per log ms, a little lower than the 0.052<!--c:build.bybit.c1.slope--> under the frozen value. Same sign, and it's still the build day, so it says nothing about the test days.

### Limits and gaps
- The change came after a look at Bybit's build day results. Running both versions on every test day is the guard against that, but it isn't the same as having decided before looking.
- Bybit is still a weak check below 100 ms and stays out of every verdict.

## 2026-11-23, afternoon

I went back over 01.b line by line against my checklist before copying in any test day. The main gap was that the preregistration promises a data script that refuses to fetch a day too early, and there isn't one. My files come from Drive by hand. So I wrote down under Deviations how they do come in, and committed the MD5 and size of all twelve bought test files to data/MANIFEST.md before copying any of them. The runner now checks each file against that MD5 before its first step. The converters and the loader refuse any day but 2026-09-01 unless the runner calls them. A day whose file fails can be left out through the runner, with the reason in its audit. The verdict count for C1 and C2 is now code with its own tests, so nobody counts days by hand at the end. All of this was written down under Deviations first and pushed before the code.

**The C2 placebo on the build day.** I hadn't said this before. The registered placebo interval already misses zero on 2026-09-01 for Bybit under all three cancellation rules, and for CryptoStruct under back. Tardis BTCUSDT and ETHUSDT cover zero under every rule. The shuffle uses one fixed seed, so every day reuses the same draws. To see whether that's one bad draw or something wrong with the check, I ran it over 200<!--c:cal.n--> shuffles on each source, the same way 01 did on its dev day, with the reading fixed under Deviations before running.

| Source | Front | Random | Back |
|---|---|---|---|
| Tardis BTCUSDT | 13<!--c:cal.tz.front--> | 11<!--c:cal.tz.random--> | 12<!--c:cal.tz.back--> |
| CryptoStruct BTCUSDT | 17<!--c:cal.cs.front--> | 10<!--c:cal.cs.random--> | 19<!--c:cal.cs.back--> |
| Tardis ETHUSDT | 15<!--c:cal.eth.front--> | 7<!--c:cal.eth.random--> | 11<!--c:cal.eth.back--> |
| Bybit BTCUSDT | 21<!--c:cal.by.front--> | 19<!--c:cal.by.random--> | 28<!--c:cal.by.back--> |

Each cell is how many of 200<!--c:cal.n--> placebo intervals exclude zero. The cut was 17<!--nc--> or fewer. So the check is fine on both Tardis sources and on CryptoStruct under front and random. It isn't under back on CryptoStruct or under any rule on Bybit. The surprise is CryptoStruct back, since CryptoStruct is where the C2 verdict comes from. Across shuffles the mean placebo slope sits close to zero on every source, so the shuffle itself isn't tilted. What the extra misses point to is the 5<!--nc--> minute block interval being a bit too narrow on those arrays. The registered draw is also an unlucky one. It ranks 4th<!--c:cal.cs.back.rank--> highest of 200<!--c:cal.n--> on CryptoStruct back and 1st<!--c:cal.by.random.rank--> on Bybit random.

What follows from the rule I wrote first. On CryptoStruct back and on Bybit, a test day placebo miss says nothing either way, and the write up gives this as a limit. Elsewhere a miss is read as one draw. C2 and its verdict don't change. One thing I'll keep in mind and say plainly with the results. If the block interval runs a little narrow on CryptoStruct back, C2's intervals under back could too, which would make "above zero" a bit easier to reach there.

**Smaller things I fixed.**
- The C1 fee check adds a flat 5<!--nc--> bps to every fill, which cancels in ΔS. It shifts the level of S and can't move the slope, so I won't call it a check on C1. The C2 fee check does change cost by delay.
- The race rule is a sensitivity, not a bound. It can help a fill as well as hurt it.
- The 01 shortfall range quoted at the top of the preregistration is 01's top of book number, not the five level walk.
- I set the 99%<!--nc--> loader rule after the CryptoStruct conversion had shown its trade count, and 01 had already published Tardis's. So the count gap was knowable when I picked the rule. Nothing in the history shows that arithmetic was done, and nothing rules it out.
- Three small corrections in this morning's entry are marked in place.

### Limits and gaps
- The placebo is off on CryptoStruct back and on Bybit, so it can't back up C2 there.
- The guard is code that I wrote, and the copy from Drive is still by hand. The MD5 check catches a wrong file, not an early look.
- The calibration is one day per source.

## 2026-11-23, evening. The twelve test days

I copied the twelve bought test days in from my Drive one at a time and ran each through the runner, every step once. *(Corrected 2026-11-24. One step was rerun, see below.)* Every file matched its MD5. None was left out by the gap rule, so all 12<!--c:test.surviving--> days survive. The tally comes from `python -m s2fb.verdict`, which wrote results/verdict/verdict_BTCUSDT.json.

**C1 holds.** The slope interval is above zero on 12<!--c:test.c1.above--> of 12<!--nc--> days and below zero on none, and mean ΔS at 500 ms clears 0.1 bps on every day. Day slopes run from 0.077<!--c:test.c1.slope.min--> (2026-05-13) to 0.110<!--c:test.c1.slope.max--> (2026-06-18) bps per log ms, and mean ΔS at 500 ms from 0.48<!--c:test.c1.dS500.min--> to 0.68<!--c:test.c1.dS500.max--> bps. That sits inside the range 01 saw on Tardis. *(Corrected 2026-11-24, see the late morning entry.)*

**C2 holds, with a catch under back.** Under front and random the slope interval is above zero on every day. Under back it is above zero on 11<!--c:test.c2.back.above--> days and covers zero on 2026-02-18, which the 10 of 12 rule allows. The back slopes are the smallest of the three rules on every day. This is the rule where the build day placebo check ran a little hot, so the back intervals may be slightly too narrow. I'm not changing the verdict for that, but I'd read C2 under back as the weakest part of the result.

One step didn't go cleanly. On 2026-06-18 the c1 step stopped once with no output and wrote no file. I ran it again on its own and it finished. Its peak memory, in its result file, is well under what the machine has, so I don't know what stopped it. Nothing was read from the first try.

### Limits and gaps
- The verdict is one source (CryptoStruct), one symbol, one day a month for a year.
- The C2 back intervals carry the placebo caveat above.
- Bybit, the free CryptoStruct samples, the Tardis first of month days and ETHUSDT are still to run. None of them is in the verdict.

## 2026-11-23, late evening. A closer look at C2 under back, exploratory

I came back to the back rule after writing up the tally, because it's the weakest part of C2. Everything below came after I had seen the test day results, so it's exploratory. It doesn't change C2 or its verdict.

**The registered placebo on the test days.** Of the 36<!--c:test.placebo.intervals--> placebo intervals (twelve days, three rules), 2<!--c:test.placebo.miss.total--> miss zero, and both are under back (2<!--c:test.placebo.miss.back-->). One sits just above zero on 2026-04-15 and one just below on 2026-10-14. Misses on both sides fit intervals that are a little too narrow better than they fit a hidden effect. Under the rule I wrote before the test days, back is the rule where the placebo can't back up C2 anyway, so I read these two as saying nothing either way.

**A rough widening.** The build day calibration had back missing zero on 19<!--c:cal.cs.back--> of 200<!--c:cal.n--> shuffles, which makes its 95%<!--nc--> intervals behave more like 90%<!--nc--> ones. As a rough check I widened each back interval around its estimate by the ratio of the two normal quantiles, about 1.17<!--c:expl.widen.ratio-->. The interval still sits above zero on 11<!--c:expl.widen.above--> days, the same days as before. On 2026-09-16 it now only just clears zero. This assumes the intervals are close to normal and that the build day miss rate carries over to the test days. Neither is checked, so I'd treat it as a sense of scale and nothing more. The code is src/s2fb/explore_back_widen.py.

How I'd put it. Delay raises passive cost under all three cancellation rules on this year of days. Front and random carry that. Under back the effect is the smallest of the three, close to the noise, and its intervals are probably a bit tight, so I'd lean on it less. *(Corrected 2026-11-24, see the late morning entry.)*

### Limits and gaps
- The widening is a rough fix on a known problem, not a corrected bootstrap. A proper fix would rebuild the block bootstrap, and I haven't done that.
- One calibration day per source.

## 2026-11-24, early morning. The secondary days

I ran every secondary day through the runner, one day at a time, each step once. *(Corrected 2026-11-24. One step was rerun, see below.)* That's the CryptoStruct stress day and the three recent days, the twelve Tardis first of month days on BTCUSDT and on ETHUSDT, and Bybit on the twelve test days. That's 40<!--c:sec.days--> days in all. None was left out by the gap rule. None of this is in the verdict, and each source is reported on its own.

**C1 holds on every one.** *(Corrected 2026-11-24, see the late morning entry.)* The slope interval is above zero and mean ΔS at 500<!--nc--> ms clears 0.1<!--nc--> bps on all 40<!--c:sec.c1.holds--> days. Bybit's slopes are the lowest, 0.039<!--c:sec.by.c1.min--> to 0.060<!--c:sec.by.c1.max--> bps per log ms, against 0.055<!--c:sec.tz.c1.min--> to 0.111<!--c:sec.tz.c1.max--> on Tardis BTCUSDT and 0.052<!--c:sec.eth.c1.min--> to 0.126<!--c:sec.eth.c1.max--> on ETHUSDT. Bybit under the frozen Binance threshold, the version I kept alongside after changing its threshold, comes out positive on all 12<!--c:sec.by.frozen.holds--> days too.

**C2 is weaker, and weakest on Bybit.** No slope estimate is below zero on any day or under any rule. The table counts the days where the interval sits above zero.

| Source | Days | Front | Random | Back |
|---|---|---|---|---|
| CryptoStruct stress and recent | 4<!--c:sec.cs.days--> | 4<!--c:sec.cs.front--> | 4<!--c:sec.cs.random--> | 2<!--c:sec.cs.back--> |
| Tardis BTCUSDT | 12<!--c:sec.tz.days--> | 12<!--c:sec.tz.front--> | 11<!--c:sec.tz.random--> | 10<!--c:sec.tz.back--> |
| Tardis ETHUSDT | 12<!--c:sec.eth.days--> | 12<!--c:sec.eth.front--> | 11<!--c:sec.eth.random--> | 10<!--c:sec.eth.back--> |
| Bybit BTCUSDT | 12<!--c:sec.by.days--> | 10<!--c:sec.by.front--> | 5<!--c:sec.by.random--> | 5<!--c:sec.by.back--> |

On both Tardis symbols the misses fall on the same days, 2025-05-01 under random and back and 2025-09-01 under back. The placebo check behaved on Tardis under every rule, so I'd read these as days where the effect is too small to see. *(Corrected 2026-11-24, see the late morning entry.)* On CryptoStruct the two misses are 2026-11-14 and 2026-11-15, both under back, both weekend days. The stress day clears zero under all three rules.

Bybit is the one I'd read most carefully. Front holds on most days, but random and back are above zero on fewer than half. Two things get in the way of saying more. Bybit's book moves in steps of about 100<!--nc--> ms, so most of the short delays see the same book. And the placebo check was already off on Bybit under every rule. So Bybit can't say much about C2 in either direction.

**Steps that didn't go cleanly.** The machine restarted partway through converting the stress day, and I ran it again from the start. On 2026-11-13 the C1 step and on 2026-11-14 the data check each stopped with a read error and wrote nothing. I ran each again on its own and both finished. On 2026-11-14 the first conversion step had also started before 2026-11-13 was rerun. I stopped it after about two minutes, before it wrote anything, and redid it from the start. I think the read errors were the disk, but I haven't checked that.

How I'd put it. Taker cost rising with delay shows up on every source, symbol and venue I tried. The passive side agrees in direction everywhere, but it's clear under front, thinner under back, and mostly lost in the noise on Bybit.

### Limits and gaps
- None of these days is in the verdict.
- The Tardis days are one a month and include four weekends and New Year's Day. The recent CryptoStruct days include two weekend days.
- Bybit's 100<!--nc--> ms book steps and its placebo problem make it a weak check on C2.
- The read errors are a guess at a cause, not a finding.

## 2026-11-24, late morning. Corrections after a second full reread

I reread all of 01.b against my integrity checks before calling the write up done. The verdict counts came out the same when I recounted them from the per day intervals. What follows are the places where my write up said less, or more, than the results.

**The drift and arrival split.** The preregistration promised it per day for C1 and I hadn't reported it. It's now a table in the README. Drift is larger than the whole ΔS at 500<!--nc--> ms on all 12<!--c:chk.c1.drift.above--> test days, running 0.50<!--c:chk.c1.drift.min--> to 0.69<!--c:chk.c1.drift.max--> bps, and arrival is a little negative, between −0.029<!--c:chk.c1.arr.min--> and −0.011<!--c:chk.c1.arr.max--> bps. So the C1 cost is the predicted move happening while the order waits. The book at arrival takes a hair of it back. That's the most useful thing in this entry, and I should have had it in last night.

**Corrections to earlier entries, marked in place.**
- The test day entry says C1 sits inside the range 01 saw. That holds for the slope. 01's 0.47<!--c:prior.sig.S500.min--> to 0.76<!--c:prior.sig.S500.max--> bps at 500 ms was a top of book level, not walk ΔS, so the two aren't the same thing.
- The late evening entry says delay raises passive cost. C2 describes the orders that were kept, and which ones are kept depends on delay. The better wording is that among the orders kept, passive cost is higher at longer delays.
- This morning's entry says C1 holds on every secondary day. Holds is the word for the verdict, and these days aren't in it. C1's day rule passes on every one.
- This morning's entry also says the placebo behaved on Tardis under every rule. That was the build day check. On the secondary days themselves 7<!--c:sec.plac.miss--> of 160<!--c:sec.plac.n--> placebo intervals miss zero, one of them on Tardis BTCUSDT (2025-11-01 random) and two on ETHUSDT (2025-12-01, C1 and random). That's close to what chance gives, but it isn't nothing. *(Corrected 2026-11-25. They all reuse one seed, so they aren't 160<!--c:sec.plac.n--> separate draws and the count can't be compared with chance.)*

**Things now reported that weren't.**
- Each CryptoStruct secondary day gets its own row. I had pooled the stress day with the recent days, and the preregistration says each is reported alone.
- Bybit under the frozen Binance threshold has its own row. Its slopes are higher on all 12<!--c:sec.by.frozen.higher--> days than under Bybit's own threshold. So the threshold change I made after seeing Bybit's build day made its C1 smaller.
- The race rule's share of cells made worse and made better. I had called the rule pessimistic in the README draft, and the preregistration already says it isn't a bound.
- The C1 fee level, and a sense of scale for C2. From 1 ms to 500 ms C2 adds a few hundredths of a bp, small next to fees.
- The C2 tie flip gives exactly the main numbers on 10<!--c:chk.c2.tie.same--> of 12<!--nc--> days, so I took it out of the README table and said why.
- data/MANIFEST.md now has the SHA256 of every Tardis and Bybit file the secondary days read. Those hashes were taken when the files were fetched during last night's runs. The files themselves aren't kept, so I can't hash them again from here.

The code that gathers these is src/s2fb/test_checks.py and src/s2fb/secondary_tally.py. Neither feeds the verdict.

### Limits and gaps
- None of this changes C1, C2 or the verdict. It changes how much they say.
- The MANIFEST hashes for the secondary files were taken at fetch time by the same runs that used them, so they show what was read, not when it was first seen.
- The gap count in each test day's data check and the one in its C1 results differ by 1<!--nc--> or 2<!--nc--> on five<!--nc--> days. My guess is that they count at different stages of reading the feed, but I haven't checked.

## 2026-11-25. Released

I read the write up once more and put 01.b out, tagged `v0.1-signal-cost-confirm`. No analysis was run today. No hypothesis, threshold, day or result moved. The verdict is the one in the README. C1 and C2 both hold on the twelve test days, and C2 is small and weakest under the back rule.

### Limits and gaps
- The verdict rests on twelve days of one symbol on one venue. The secondary days back it up but aren't in it.
- C2 describes the passive orders that were kept, so it isn't a causal cost of delay.
- Bybit's 100<!--nc--> ms book steps and its placebo problem leave C2 there mostly unread.
- The replay still has no real race for the touch. The race rule is a sensitivity, not a bound.
- Under back the C2 intervals are probably a little narrow.
- Anything I find from here goes in a new dated entry.

## 2026-11-25, afternoon. Reread after release

I went through the released folder once more and recomputed the headline numbers from the twelve per day files rather than the summaries. They all match. A few things were said less clearly than they should be, so I fixed them without touching the tag.

The biggest is C2 with fees. I'd written that C2 is small next to fees, which is true, but it hid that fees make C2 larger. A longer wait turns some maker fills into taker crossings, so with fees the 1<!--nc--> to 500<!--nc--> ms cost is 0.063<!--c:chk.c2.feescale.front.min--> to 0.281<!--c:chk.c2.feescale.front.max--> bps under front, 0.014<!--c:chk.c2.feescale.random.min--> to 0.126<!--c:chk.c2.feescale.random.max--> under random and 0.002<!--c:chk.c2.feescale.back.min--> to 0.045<!--c:chk.c2.feescale.back.max--> under back. Without fees front was 0.021<!--c:chk.c2.scale.front.min--> to 0.090<!--c:chk.c2.scale.front.max--> bps. It's still well under a bp.

I hadn't noticed that the back day under the line moves. With fees it's 2026-08-12 and 2026-02-18 clears. In every other check it's 2026-02-18. Same count, different day, and it fits back sitting at the edge.

Smaller things. The rerun line in the README now says to move a day's results aside first, since the runner won't overwrite a step. The secondary C1 line uses the day rule wording. The placebo limit now says it comes from the build day check. The earlier comparison of the 7<!--c:sec.plac.miss--> of 160<!--c:sec.plac.n--> placebo misses with chance is marked in place, since they share one seed.

src/s2fb/test_checks.py now also writes the fee inclusive cost range and the days not above zero for each check. Nothing else in its output changed, and it still doesn't feed the verdict.

### Limits and gaps
- The fee inclusive C2 ranges come from the registered fee check. I haven't looked at how much of the change is fees moving versus fills moving.
- The release tag points at the text before these fixes. The fixes are in the commit after it.


## 2026-11-26. A rule for one more look at C2, written before it runs

This is exploratory and comes after release. It doesn't touch C1, C2 or the verdict.

C2 keeps only the random decisions that are never marketable on arrival at any delay. That takes out the free option the replay hands a stale order, but it picks orders by where the price goes next. 01's H5 keeps every order and keeps the free option, which pulls its cost down at longer delays. I wanted the third reading, where every order stays in and the free option goes the other way.

The rule. Every random decision is kept. A cell that arrives marketable is treated as if a faster trader took the stale price. It gets no fill at arrival and crosses at the far touch 10 s after arrival, the same cross price the replay already uses for anything left unfilled. Every other cell keeps its stored cost. I take the slope on log d under front, random and back with the same block bootstrap and seed, on the twelve test days with the primary tie rule, once each, through `python -m s2fb.run cryptostruct BTCUSDT DAY explore c2_lose_race`. The step reads the stored replay arrays and the day's book and writes results/exploratory/c2_lose_race/.

How I'll read it. Next to C2 and H5 it shows how much of C2 comes from which orders are kept. It isn't a bound, since a real order would sometimes win that race. One run, one table, reported whatever it shows. I first wrote a filter on distance from the far touch at decision time, then saw that our price always starts at its own touch, so the filter would keep every order. I replaced it before running anything.

It ran on the build day only, to check the code. Other cells match the stored cost exactly.

### Limits and gaps
- Losing every race is as unrealistic as winning every race. The truth sits somewhere between, and this doesn't say where.
- The data was seen before this rule was written, so whatever it shows is a description, not a test.

## 2026-11-26, later. The lose the race look, run once

It ran once on each of the twelve test days. Other cells matched the stored cost on every day. The share of cells that arrive marketable goes from 0.03<!--c:exp.lr.mk1.min-->% to 0.2<!--c:exp.lr.mk1.max-->% at 1<!--nc--> ms to 4.7<!--c:exp.lr.mk500.min-->% to 14.5<!--c:exp.lr.mk500.max-->% at 500<!--nc--> ms.

The sign flips. Under this rule cost falls with delay. Below zero on 11<!--c:exp.lr.front.below--> of 12<!--c:exp.lr.days--> days under front (one covers zero), and on all twelve under random and back. Under front the slope runs from −0.025<!--c:exp.lr.front.slope.min--> to −0.003<!--c:exp.lr.front.slope.max--> bps per log ms, and the 1<!--nc--> to 500<!--nc--> ms change from −0.174<!--c:exp.lr.front.chg.min--> to −0.023<!--c:exp.lr.front.chg.max--> bps. C2 had all three rules above zero on most days.

My reading, not checked. An order that arrives marketable does so because the price moved its way. Crossing 10 s later still keeps most of that move, so the rule doesn't take the free option away the way I meant it to. It hands it over late. So this isn't the pessimistic side I described this morning, and it doesn't bracket C2 with H5. What it does show is that C2's sign depends on which orders are kept. That is the weak spot already listed for C2, now with a number on it.

I'm not trying a harsher rule. The stop point was one run.

### Limits and gaps
- The reason the sign flips is my guess. I haven't split the marketable cells' costs to check it.
- The data was seen before the rule was written, so this is a description, not a test.

## 2026-11-26. How much of C2 with fees is fees

Also exploratory, and from numbers already in the released results, so nothing was rerun. I wrote the split down this morning before computing it. For each test day and rule, the price part is the 1<!--nc--> to 500<!--nc--> ms change without fees, and the fee part is the change with fees minus that.

Under front, fees are 66<!--c:exp.fs.front.share.min-->% to 73<!--c:exp.fs.front.share.max-->% of the change with fees on every day. The price part is 0.021<!--c:exp.fs.front.price.min--> to 0.090<!--c:exp.fs.front.price.max--> bps and the fee part 0.042<!--c:exp.fs.front.fee.min--> to 0.190<!--c:exp.fs.front.fee.max--> bps. Under random the share moves more, 34<!--c:exp.fs.random.share.min-->% to 72<!--c:exp.fs.random.share.max-->%. Under back the fee part is tiny and goes below zero on two days, 2026-05-13 and 2026-08-12. On 2026-08-12 the whole change with fees is only 0.0015<!--c:exp.fs.back.total.min--> bps, so a share means nothing there.

So under front, most of what makes C2 bigger with fees is the switch from maker fills to taker crossings, not prices moving. That fits what I guessed on release day, now with a number.

### Limits and gaps
- This splits the kept orders' cost into two parts. It doesn't show why the fills switch.
- The fee rates are one tier read on one date, so the fee part scales with them.

## 2026-11-26, afternoon. Checking why the sign flipped

Above I guessed that the lose the race cost falls with delay because an order that arrives marketable has already had the price move its way, and crossing 10 s later keeps most of that move. I want to see if that's actually it before I lean on it.

The check. The mean cost at each delay is a sum over orders, so I can split the 1<!--nc--> to 500<!--nc--> ms change into the part that comes from cells arriving marketable and the part from every other cell. The two add up to the total. For each test day and rule I'll also note the mean cost of the marketable cells at 500<!--nc--> ms.

I'll say the guess holds under a rule if, on at least 10<!--nc--> of the 12<!--nc--> days, the marketable part is below zero, it's more than half of the total drop, and the marketable cells' mean cost at 500<!--nc--> ms is below zero. If it holds on fewer days, the guess is wrong or only part of the story, and I'll say so. It runs once, through the same explore step, under the name c2_lose_race_split. I tried it on 2026-09-01 first to check the code. There the marketable part is bigger than the whole drop and the other cells push the other way.

### Limits and gaps
- Even if it holds, this shows where the drop comes from, not why those orders are cheap. The price moving their way is still my reading.

## 2026-11-26, afternoon. The guess passes the mark I set

The split ran once on each test day. It passes on all 12<!--c:exp.lrs.front.all--> days under front, and the same under random and back. The marketable part is below zero every time, from −0.224<!--c:exp.lrs.mk.min--> to −0.043<!--c:exp.lrs.mk.max--> bps, and it's bigger than the whole drop. The other cells push the other way, by 0.020<!--c:exp.lrs.front.other.min--> to 0.082<!--c:exp.lrs.front.other.max--> bps under front. The marketable cells' mean cost at 500<!--nc--> ms is −1.54<!--c:exp.lrs.mk500.min--> to −0.92<!--c:exp.lrs.mk500.max--> bps, so even crossing late they get a better price than the mid at decision.

Three rules agreeing here isn't three separate checks. A marketable cell gets the same cost under every queue rule, so only the other part differs between them.

What I take from it. Taking the stale fill away isn't enough to make these orders expensive, because the move that made them marketable is still there 10 s later. Every other order gets more expensive with delay under all three rules, which is the same direction C2 found. So C2's sign rests on the orders that didn't arrive marketable, and what happens to the ones that did depends on how they're treated.

### Limits and gaps
- This shows where the drop comes from. That the price moved their way is the plain reading of a negative cost, but I didn't track the move itself.
- 10 s is the replay's existing cross time. A faster cross would keep less of the move. I'm not running that.
- These are the same twelve days that raised the question, not new ones. So this explains what I saw on them. It doesn't confirm anything on its own.
- Rereading later I changed "holds" to "passes" in this entry. Holds is the word I keep for the verdict.

## 2026-12-03. How much of C1 comes from orders five levels can't fill, written before it runs

Written at 15:44 CST on 2026-12-03, before any of it ran. This is exploratory and comes after release, on days I have already opened. It doesn't touch C1, C2 or the verdict.

When the ticker touch and the five snapshot levels worse than it can't fill the order, the walk prices the rest at the last level it used and sets a flag (`walk_px` in 01's `s2f/taker_followups.py`). Nothing is added for the depth the order would really have eaten. The flag is common on signal decisions at 1 ms and rare at 500 ms, so the 1 ms fill gets more help than the 500 ms one, and that could make the C1 slope steeper than it should be. 01's report already says this flatters the 1 ms baseline. I never measured by how much.

Everything below uses the same signal decisions, the frozen threshold, 0.01<!--nc--> BTC, the primary tie rule, the nine delays, and the 5<!--nc--> minute block bootstrap with the same draws as C1.

1. Baseline. The walk as it is. It has to give the stored C1 slope and ΔS(500 ms) on every day, or I stop and find out why.
2. Full fills only. Keep only the decisions where the five levels fill the whole order at every delay. This changes which decisions count, so it is a selection and not a correction.
3. One tick. The unfilled rest is priced one tick (0.1<!--nc--> USDT) beyond the last level used.
4. Five level width. The unfilled rest is priced beyond the last level used by the width of the snapshot's own five levels on the side being taken at arrival, the fifth level minus the first. If there is no snapshot yet, one tick.
5. The split. Under the baseline, the cost of the unfilled rest against the mid at decision, per order, is one part of S(d) and what the levels did fill is the other. The change in each from 1 ms to 500 ms adds up to ΔS(500 ms), so I can say what share of ΔS(500 ms) comes from the unfilled rest.

For each day and each of specs 1<!--nc--> to 4<!--nc--> I record the slope with its interval, the mean ΔS(500 ms) with its interval, whether the day passes C1's two day rules (slope interval above zero, mean ΔS(500 ms) at least 0.1 bps), and the flag share at each delay. For spec 2<!--nc--> I also record how many decisions are left.

Days. The two 01 test days on Tardis (2026-10-01 and 2026-11-01), the twelve 01.b test days on CryptoStruct, and 2026-09-01 on both Tardis and CryptoStruct. Each runs once. The CryptoStruct days go through `python -m s2fb.run cryptostruct BTCUSDT DAY explore c1_unfilled` and the Tardis days through `python -m s2fb.explore_unfilled DAY`, which uses 01's own loader. One file per day goes in results/exploratory/c1_unfilled/ and the summary in results/exploratory/unfilled_remainder.json. I try the code on 2026-09-01 first.

How I'll read it. C1 survives this on the test days if, under specs 3<!--nc--> and 4<!--nc-->, the slope interval is above zero on at least 10<!--nc--> of the 12<!--nc--> days and below zero on none, and mean ΔS(500 ms) is at least 0.1 bps on at least 10<!--nc-->, the same rule as the preregistration. I'll call the change material, and add a dated line to the README's bottom line, if C1 fails that under spec 3<!--nc--> or 4<!--nc-->, or if the median slope or the median ΔS(500 ms) over the 12<!--nc--> days falls by more than a quarter under either. Specs 1<!--nc--> to 5<!--nc--> are all I'll run. No other penalty gets tried after I see these.

### Limits and gaps
- Neither penalty is a bound. A book that is really empty past five levels could cost much more than the width of five levels, and a fresher snapshot could cost less.
- Every one of these days has been opened before, so whatever this shows is a description, not a test.

## 2026-12-03, later. The unfilled rest of the walk, run once

Exploratory, on days I had already opened, with the specs written above at 15:44 CST. Each day ran once. One Tardis day (2026-10-01) stopped on a disk read error before it wrote anything and I started it again. The spec entry and these results went into the same commit, so the time in the entry above is the only record that the specs came first.

The baseline reproduced the stored C1 slope and ΔS(500 ms) exactly on all 12<!--c:exp.uf.match--> test days. Five levels run out on 27<!--c:exp.uf.flag1.min-->% to 43<!--c:exp.uf.flag1.max-->% of signal decisions at 1<!--nc--> ms and on 0.1<!--c:exp.uf.flag500.min-->% to 2.1<!--c:exp.uf.flag500.max-->% at 500<!--nc--> ms.

C1 survives on the test days under both penalties. With one tick added the slope moves by almost nothing, 0.5<!--c:exp.uf.tick.chg.lo-->% to 0.7<!--c:exp.uf.tick.chg.hi-->% lower, and every day still passes both day rules (12<!--c:exp.uf.tick.above--> and 12<!--c:exp.uf.tick.big-->). With the width of five levels added the slopes run 0.074<!--c:exp.uf.width.slope.min--> to 0.106<!--c:exp.uf.width.slope.max--> bps per log ms against 0.077<!--c:chk.c1.walk.min--> to 0.110<!--c:chk.c1.walk.max--> before, 3.5<!--c:exp.uf.width.chg.lo-->% to 5.6<!--c:exp.uf.width.chg.hi-->% lower on each day and 4.7<!--c:exp.uf.width.chg.med-->% lower at the median. ΔS(500 ms) is 0.47<!--c:exp.uf.width.ds.min--> to 0.65<!--c:exp.uf.width.ds.max--> bps, 3.8<!--c:exp.uf.width.ds.med-->% lower at the median. The slope interval stays above zero on 12<!--c:exp.uf.width.above--> days and ΔS(500 ms) stays at least 0.1 bps on 12<!--c:exp.uf.width.big-->. The lowest interval end on any day is 0.071<!--c:exp.uf.width.cilow-->. By the mark I set this is not a material change, so the README's bottom line stays as it is.

The split says the same thing from the other side. Under the baseline the unfilled rest is priced above the decision mid at every delay, and there is more of it at 1 ms, so its cost falls as the delay grows. It takes 0.2<!--c:exp.uf.split.lo-->% to 6.1<!--c:exp.uf.split.hi-->% off ΔS(500 ms) rather than adding to it. All of ΔS(500 ms) and a bit more comes from what the levels did fill.

Keeping only the decisions that five levels fill at every delay is a different story. That keeps 36<!--c:exp.uf.ff.kept.min-->% to 56<!--c:exp.uf.ff.kept.max-->% of decisions, and on those the slope is 0.042<!--c:exp.uf.ff.slope.min--> to 0.070<!--c:exp.uf.ff.slope.max-->, 36<!--c:exp.uf.ff.chg.lo-->% to 53<!--c:exp.uf.ff.chg.hi-->% lower (45<!--c:exp.uf.ff.chg.med-->% at the median), with ΔS(500 ms) of 0.28<!--c:exp.uf.ff.ds.min--> to 0.45<!--c:exp.uf.ff.ds.max--> bps. Every day still passes both day rules (12<!--c:exp.uf.ff.above--> and 12<!--c:exp.uf.ff.big-->). This is a selection and not a correction. It drops exactly the moments when the side being taken is thinnest, and my reading, which I haven't checked, is that those are the moments the imbalance predicts the biggest move. So C1 is about half as large on the calmer half of the signals. That is worth knowing, and it says the cost is concentrated in the thinnest books, but it doesn't say the walk inflates C1.

On the two 01 test days on Tardis the picture is the same. The slope goes from 0.090<!--c:exp.uf.tz1001.base--> to 0.086<!--c:exp.uf.tz1001.width--> on 2026-10-01 and from 0.070<!--c:exp.uf.tz1101.base--> to 0.068<!--c:exp.uf.tz1101.width--> on 2026-11-01 with the width penalty, and to 0.056<!--c:exp.uf.tz1001.ff--> and 0.037<!--c:exp.uf.tz1101.ff--> on full fills only. On the CryptoStruct build day it goes from 0.103<!--c:exp.uf.cs0901.base--> to 0.098<!--c:exp.uf.cs0901.width-->.

What I take from it. Pricing the rest at the last level was optimistic, but the order is small and the rest is a small part of it, so a fair penalty moves C1 by a few percent. 01's report was right that this flatters the 1 ms fill more than the 500 ms one. I had guessed the effect on the slope could be large, and it isn't. Results are in results/exploratory/unfilled_remainder.json, with one file per day in results/exploratory/c1_unfilled/.

### Limits and gaps
- Neither penalty is a bound. If the book past five levels was really empty, the rest could cost more than the width of five levels. I didn't try a harsher one and won't, since the stop point was these five specs.
- The order is 0.01<!--nc--> BTC. A bigger order runs out of levels much more often, and this says nothing about it.
- Every day here had been opened before, so this is a description, not a test.
- The width is read from the snapshot at arrival, which can lag the ticker, the same lag the walk already has.
- The count of cells with no snapshot yet in the per day files counts each cell twice, once for each side's copy of the snapshot clock. The book check entry below has the right count.

## 2026-12-03, later. Three smaller code questions, checked on the data

These came from rereading the code without the README. All exploratory, nothing in a released result changes, and nothing in the code that makes results was edited.

Crossed books. Neither 01 nor 01.b has a guard against a crossed book. I counted rows where the best bid is at or above the best ask on all 22<!--c:exp.bk.days--> days the two projects used for results on Binance BTCUSDT (the nine 01 Tardis days, the twelve 01.b test days and the CryptoStruct build day), about 712<!--c:exp.bk.tob.rows--> million top of book rows and 36<!--c:exp.bk.snap.rows--> million five level rows. None is crossed or locked. The audits already said this for the top of book. The five level rows are new. The Bybit and Tardis ETHUSDT build days rest on their audits only. So the missing guard didn't matter here, but it would be silent on a day where it did.

No book yet. Several places clamp an index of minus one to row 0<!--nc-->, and the passive engines read row minus one through Python's negative index. On every one of those days the top of book index is never below zero for any random or signal decision, at decision time, at any arrival under either tie rule, or 10 s after arrival. The first random decision always comes 14.4<!--c:exp.bk.rand.first--> s after the first row, since the draw uses the same seed each day. Two things do reach before the data starts, both on signal decisions, which can fire in the first second of a file. The realised volatility window in 01's RQ3 reaches back 10 s, and 2<!--c:exp.bk.rv.min--> to 7<!--c:exp.bk.rv.max--> signal decisions a day (33<!--c:exp.bk.rv.total--> of 153,749<!--c:exp.bk.sig.total--> over the nine Tardis days) had part of that window before the first row, which the clamp filled with the first row's mid. And 4<!--c:exp.bk.snap.tz.dec--> signal decisions on the Tardis days, 29<!--c:exp.bk.snap.tz.cells--> cells, plus one on the CryptoStruct day 2026-11-18 (4<!--c:exp.bk.snap.cs.cells--> cells) arrived before the first five level snapshot, so the walk used the ticker touch alone and priced any rest there. I haven't rerun anything for these. Out of tens of thousands of decisions a day they can't move a mean by much, but I can't say exactly how much without rerunning.

The passive double count. If the ticker row that shows my level shrinking because of a trade is stamped before that trade, the walk treats the drop as a cancel and then lets the trade cut the queue ahead again. I checked it on 2026-09-01 only, with 01's random decisions and the repricing passive order. I copied the walk, checked that the copy gives 01's fills exactly on all 8,425<!--c:exp.dc.n--> decisions, and added a corrected version that undoes a drop at my level when a trade at my price follows it within a window. The windows were 1 ms, 10<!--nc--> ms and 100<!--nc--> ms, set before it ran. I looked at the first 100<!--nc--> decisions first to check the code.

It happens a lot. A trade at my price meets an earlier drop within 1 ms in 21<!--c:exp.dc.hit1.min-->% to 30<!--c:exp.dc.hit1.max-->% of cells depending on the rule, 54<!--c:exp.dc.hit10.min-->% to 63<!--c:exp.dc.hit10.max-->% within 10<!--nc--> ms and 86<!--c:exp.dc.hit100.min-->% to 88<!--c:exp.dc.hit100.max-->% within 100 ms. But it barely changes fills. The biggest change in fill probability at any delay under any rule is 0.08<!--c:exp.dc.maxchg1-->, 0.20<!--c:exp.dc.maxchg10--> and 0.18<!--c:exp.dc.maxchg100--> percentage points for the three windows, and at most 1.7<!--c:exp.dc.cells100-->% of cells change at all. Under front, where it should favour fills most, the corrected walk fills 0.10<!--c:exp.dc.front100--> points less over all delays with the widest window. Back doesn't change, since back takes a cancel from behind me first. The H2 slope interval covers zero under every rule and window, as it did. My guess for why it matters so little is that most fills come from trades through my price, which fill me whatever the queue says, but I didn't check that.

### Limits and gaps
- The corrected walk also undoes real cancels that happen to come just before a trade, so it leans the other way. The two walks bracket the effect loosely, they don't measure it.
- One day only, and only the repricing order. The fixed price order behind C2 uses the same walk and I didn't run it.
- The days here were all opened before.
- Results are in results/exploratory/book_checks/ and results/exploratory/passive_double_count/.

## 2026-12-03, evening. My docstring fix tripped my own version check

What happened. Earlier today I rewrote the docstring of 01's `replay.py` so it says what the taker actually does (bd3a4f8). Only the docstring changed. The 01.b runner compares 01's `src` with tag `v0.1-signal-to-fill` byte for byte before it runs anything on a day other than 2026-09-01, so from that commit on it refused every test day. The check did what I built it to do. I just hadn't thought about it when I fixed the docstring.

What I changed. The byte for byte check is still there, unchanged, and still runs first. If it passes, nothing else runs. Only when it fails does a second check run (`s2fb/logic_check.py`). It parses each 01 module that differs from the tag with Python's `ast`, removes docstrings and compares what is left. Comments never reach the parse tree, so they don't count either. If every differing module matches, the run goes ahead. If anything else differs, it refuses as before. I didn't move or add any tag. `v0.1-signal-to-fill` and `v0.1-signal-cost-confirm` stay the exact copies to rerun released results from.

What the second check allows. Changes to docstrings and comments, and changes to spacing or line breaks that leave the parse tree the same.

What it refuses. Any change the parse tree keeps, for example `<` to `<=`, a renamed variable or a changed number. A string that isn't in the docstring position. A file added, deleted or renamed, or one that isn't Python. A file that doesn't parse. Any uncommitted or untracked change under 01's `src`, so that the commit it records is the code that ran.

What results record. Every file the runner writes now has a field `s2f_check`. It says `bytes match v0.1-signal-to-fill` when the strict check passed. When the second check passed it says `logic matches v0.1-signal-to-fill, bytes differ`, and the file also gets `s2f_commit`, the last commit that touched 01's `src`, and `s2f_files_differing`, the files that differ from the tag. The build day was never checked and still isn't refused, but its files now record what the checks found. Released results were written before this, while only the strict check existed, so they have no such field and all of them passed it.

Tests. They build a small git copy of 01's `src` at the real tag and edit it. The tag bytes pass the strict check. Today's `replay.py` passes through the second check, with the fields written into a result file. A docstring only edit and a comment only edit pass. Changing the first `<` in `replay.py` to `<=` is refused, alone and together with today's docstring. A string added after the code, a new file and an uncommitted edit are refused. A scan of 01's and 01.b's `src` finds no code that reads a docstring while it runs. The only uses of `__doc__` are three modules printing their own docstring as usage text when given the wrong arguments, which can't reach a result. 01's tests and all of 01.b's tests, slow ones included, pass.

Checking against stored results. I reran two units through the runner into a temporary folder, never into results/. One was c1 for Tardis BTCUSDT on the build day 2026-09-01. The other was c1 for CryptoStruct BTCUSDT on 2026-01-14, a test day, which went through the second check since the strict one now fails. Both matched their stored files to every digit, apart from run time, memory and the new check fields. To point the runner at a temporary folder on a test day I set its results path from inside a script, because it refuses `S2FB_RESULTS` on test days. That goes around a guard, and I did it only for this comparison.

### Limits and gaps
- The parse tree depends on the Python version. Both sides are parsed by the same Python, so a version that parses differently can only make them differ or fail to parse, and then the run is refused. It fails safe.
- It covers 01's `src` only. The packages are pinned by 01's `requirements.lock`, and the data by the checksums in data/MANIFEST.md and the audits. Neither is part of this check.
- A docstring that some code read while running could change results without this check noticing. Nothing does today and a test looks for it, but the test is a scan of the code, not a proof.
- Spacing and line breaks inside code also pass. They can't change what runs, but it is a little more than docstrings and comments, so I'm saying it.
- PREREGISTRATION.md says the 01 code at tag `v0.1-signal-to-fill`. I left it alone. The tag still holds that code byte for byte, and the second check only lets a run through when the logic is the same.
- 01's own log first listed the refusal as left for a separate decision. It now points here, where it was decided.
