# Osiecki (2026), The Latency Cliff

## Citation
Alexis Osiecki (2026). *The Latency Cliff. How fast a secondary crypto venue reprices the leader, and what it costs a passive quote*. Working paper dated 3 December 2026, posted on SSRN 14 December 2026, abstract 7779280, [doi:10.2139/ssrn.7779280](https://doi.org/10.2139/ssrn.7779280). 12 pages. SSRN lists the author at Lys Partners, Paris. The PDF header reads "WEYLS". As far as I know it isn't peer reviewed.

## Reading depth
I read the whole paper on 2026-12-21, all twelve pages. That's the abstract and main results table, Sections 1 to 9, Tables 1 to 4, the captions of Figures 1 to 6 and the references. The figures came through as text only, so anything I say about their shape comes from the text describing them, not from reading the charts.

What I checked. Every premium in Table 4 against S(0) minus S(L) (all agree to rounding, 0.37 against 0.38 at 64 ms and 1.22 against 1.23 at 70 ms on the alts). Every saving in Table 4 against notional avoided times the markout of the avoided fills (all agree to rounding). The 60% and 42% lost between 64 and 70 ms, the 18% and 34% lost by 60 ms, and the 14% lost in the millisecond after 66 ms on the alts. The geography, 9,560 km over c gives 31.9 ms, times 1.47 gives 46.8 ms, 66.2 over 46.8 gives the stretch of 1.41, and 1.41 times 9,560 km is about 13,500 km. The majors' contract days, 3 times 54 is 162.

What I couldn't check. Anything that needs the data. The raw capture is proprietary. The paper says the tables behind every figure are available on request, and no code is linked.

## Core idea
Binance USD-M perpetuals lead price discovery and are matched in Tokyo. Kraken Futures follows and is matched in London. One host in London, 3 ms from Kraken's engine, records both venues for 54 days with one clock. The paper asks how fast Kraken reacts to a Binance move, and what a late Binance feed costs a maker resting on Kraken.

## Data
- Majors BTC, ETH and SOL, 19 September to 15 November 2026, 54 days, 18,682,832 passive fills, $31.8 bn traded. Twelve unnamed mid cap contracts with median Kraken spread of 3 to 13 bp, 19 September to 5 November, 4,064,098 fills, $3.71 bn (Table 1, p. 3). Four wider contracts are dropped for too little data.
- Kraken full book, trades and tickers. Binance depth, trades and best quotes. A day enters only if its rebuilt books match the venues' snapshots (p. 3).
- Block trades and position terminations on Kraken are excluded.

## Method
- An event is one Binance best quote update whose mid move beats the day's 99.9th percentile of single update moves, after 500 ms of quiet and at least 2 s after the last event (p. 4). There are 771,772 events on the majors and 403,914 on the alts.
- The reaction kernel counts Kraken taker orders per ms around each event against their rate 300 to 100 ms before it.
- The cancel rule. A maker cancels when the Binance mid moved at least θ against the quote over the last 100 ms, seen through a feed of latency L plus 0.2 ms to reach Kraken. θ is 2 bp on the alts and 0.5 bp on the majors, with 0.5, 1, 2 and 4 bp as checks.
- The saving S(L) is the 1 s markout loss of the fills the rule flags, per unit of all notional traded. Fills are held fixed, so S(L) is the value of the feed on recorded fills, not a strategy's profit. Intervals are 500 draw bootstraps over days.
- Latency is read two ways. On venue clocks, which assumes Binance's timestamps are right to a few ms. On the author's own clock, as ms of advance over the host's own Binance feed, whose daily floor is 104.3 to 105.9 ms.

## Main results
- Same way Kraken taker orders peak in the 67th ms after a Binance event, about 2,200 times the pre event rate on the alts and 170 times on the majors (p. 5). The abstract says "up to 2,000 times".
- At zero latency the rule avoids 31.2% of alt notional and 38.5% of major notional. Those fills lose 4.57 bp and 1.30 bp at 1 s and carry 60% and 67% of the 1 s adverse selection. The saving is 1.43 bp (1.29 to 1.59) per unit traded on the alts and 0.50 bp (0.43 to 0.57) on the majors (Table 4, p. 9).
- Half the saving is gone at 66.2 ms (65.9 to 66.6) on the alts and 64.6 ms (63.6 to 65.2) on the majors. At 75 ms it is 0.04 bp and 0.02 bp, with intervals containing zero. At 106 ms the flagged fills earn, +0.98 bp on the alts, so the rule costs money.
- On the own clock the saving shows up only once the feed is 36 ms ahead of the public cloud path and is nearly complete at 50 ms (p. 10).
- Thirteen contracts with at least 30 days have half value latencies from 62.3 ms (ETH) to 68.9 ms, median 66.1 ms (p. 10). Half samples, weekdays and weekends, the four thresholds on the alts and a 200 ms window give the same cliff. A flipped sign placebo flags fills that earn.

## Limits
- Eight weeks, one market regime, three majors. One pair of venues.
- The absolute ms scale rests on Binance's clock. The own clock results don't, but they place the cliff against a cloud path, not the event.
- Only executed trades are seen. Late cancels and orders that found no quote aren't. The author says so (p. 11).
- The saving is before fees, ignores lost queue position and assumes the flow wouldn't change.
- The author trades in these markets (disclosure, p. 12). The alts aren't named.

## Slips I found
- Section 3 says the Binance delay floor held "across 55 days" (p. 4). The sample is 54 days. Section 7 says "every day of the sample".
- The abstract's "up to 2,000 times" against "about 2,200 times" in Section 5.
- On the majors, one event in ten has its first same way Kraken order before 44 ms, sooner than light in glass from Tokyo (p. 6). The author reads it as information common to both venues. A Binance clock offset would look similar, which is why the own clock check matters.

## How it bears on my work
- 01 measures a taker on Binance, the leader, acting on its own book imbalance, with delay costs against a 1 ms baseline in bps of price per decision. This paper measures a maker on a follower venue protected by a signal from the leader, in bp of 1 s markout per unit of all notional traded. Different side, venue, signal and unit, so no number here can be set against 01's 0.52 to 0.66 bps at 500 ms. Both say a late signal costs money in BTC perpetuals.
- The shape differs, and the paper explains why. On a follower the cost of a late feed is a cliff set by one transmission path from Tokyo. On the leader, where 01 sits, there's no single path to beat, and in 01 and 01.b the cost grows smoothly with log delay out to 500 ms. My reading, not tested. The 01.b split, where drift and not the arrival touch carries almost all the cost, fits a leader whose own price moves away.
- For 02, it's a measured, race shaped delay cost curve with a published shape, next to smooth models like Moallemi and Sağlam (2013). Any 02 claim about the shape of the cost of latency should say which kind of venue it means.
