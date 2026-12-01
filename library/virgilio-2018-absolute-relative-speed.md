# Virgilio (2018), Absolute vs. Relative Speed in High-Frequency Trading

## Citation
Gianluca Piero Maria Virgilio (2018). *Absolute vs. relative speed in high-frequency trading*. Algorithmic Finance 7:71-86. [doi:10.3233/AF-180253](https://doi.org/10.3233/AF-180253).

I read the published article, 16 pages. Page numbers in this note are the journal's own, pp. 71 to 86. My 2026-11-28 literature search listed it as 2019 from the citation database. The article itself says 2018.

## Reading depth
I read it all the way through, every section, the two Petri net diagrams (Figures 1 and 2), the ten panel order book sequence in Figure 3, Tables 1 and 2, the two footnotes and the reference list. I worked through the matrix examples on pp. 78 to 81 by hand and recomputed every percentage in Table 2. I did not go back to the sources it leans on (Nanex 2010, the CFTC-SEC report, the LSE press release, Johnson and Zhao 2012) to check how it reports them. There is no appendix and no online material that I know of. Later the same evening I went back over Figures 1 to 3 and Tables 1 and 2 page by page against this note and redid the Table 2 percentages. Nothing changed. Table 1 Panel B has ten sequential cells out of sixteen, as the text says.

## Core idea
Most work on speed is about relative speed, one trader against another. The paper argues that the speed of the exchange's matching server is a second, "absolute" speed that the system runs at, and that traders who send orders faster than the server can process them can destabilise the market however fast the server is (abstract, p. 71; pp. 75 to 77). It makes the case in three steps. A Petri net producer consumer model says the exchange can't keep pace with traders in principle (pp. 78 to 82). A worked order book example shows a stop loss sell order filling two ticks lower because a bid was cancelled and requoted lower while the exchange was busy with a trade (pp. 82 to 83). Counts of cancellations just after trade runs on CME Globex in the week of the May 6, 2010 Flash Crash are offered as evidence that the threat is real (pp. 83 to 85).

## Data
- CME Globex audit trail data for May 3 to 7, 2010, the same window each day from 18:39:00 to 18:45:28, 580,684 events in all (pp. 83 to 84). The paper does not name the contract, give a time zone, or say how the events split across days or types.
- The audit trail is commercial and anonymous, so no trader can be tagged as high frequency or not. The paper calls its counts a proxy (p. 85).
- Background figures are quoted from others, never computed. The LSE's October 20, 2010 press release gives an average trade time of 126 microseconds and 99.9% of trades under 400 microseconds (p. 77, no reference given). Nanex (2010) reports NYSE quote delays on May 6 (p. 82). Johnson et al. (2013) count 18,520 extreme events from 2006 to 2011 (p. 75).

## Methods
- Theory. A Petri net with traders as producer and the exchange as consumer (Figure 1, p. 78), then a pared down "efficient" version in which the producer can fire again at once (Figure 2, p. 80). Equations 4.1 and 4.2 sum the time per operation over traders, securities and price levels for each side, and 4.3 asks that the consumer's cycle time stay at or below the producer's (pp. 79 to 80). The argument is about which terms each side can run in parallel. The exchange can split by security but not by trader or price level (eq. 4.6), while traders can split on everything (eq. 4.7) (pp. 80 to 81). No times or rates are ever put into these equations.
- Table 1 (p. 81) lists, for two orders on the same security and price, which pairs of buy, sell, quote and cancel the exchange must handle one after the other. Ten of the sixteen pairs must be sequential (p. 82), which I counted and agree with.
- Figure 3 (p. 82) is a stylised sequence, with no data behind it.
- Evidence. Cancellations at the top of the book in three bins after the end of a trade run (a trade plus the stop losses it sets off), within 1 ms, 1 to 3 ms and 3 to 10 ms, counted per day. May 6 is compared with each other day as a percentage excess (Table 2, p. 84). There is no volatility measure, no count of trade runs, no other time of day and no statistical test.

## Main results
- The theory concludes there "seem to be no way" the exchange can keep pace with traders on speed of execution, and the author grants that in practice exchanges usually cope (p. 81).
- In Figure 3 the stop loss is set at 98, the 97 bid is cancelled and replaced at 96 while the trades at 98 and the stop loss are still being processed, and the stop loss fills at 96 (pp. 82 to 83). The paper says this works because exchanges usually lock only the top of the book during a trade (p. 83).
- CME Globex works out what a trade and its stop losses will do before running it and queues any cancel that arrives meanwhile, so the Figure 3 sequence can't happen there. Cancels of orders outside the affected price levels do go through (pp. 83 to 84). The conclusion says CME is immune to the Figure 3 scenario but that the time this check takes lets panicked traders start a loop of cancels, stop losses and falling prices (p. 85).
- Table 2 (p. 84). Within 1 ms of a run's end there were 4,125 cancellations on May 6 against 2,359, 2,100, 2,176 and 2,059 on May 3, 4, 5 and 7, so May 6 was 74.86% to 100.34% higher. From 1 to 3 ms it was 3,888 against 2,471, 1,894, 2,357 and 2,283 (57.35% to 105.28% higher). From 3 to 10 ms it was 7,529 against 6,860, 5,443, 5,352 and 6,764 (9.75% to 40.68% higher, using the printed figures).
- The author reads this as many high frequency traders panicking on May 6 and cancelling more, which drains liquidity and feeds volatility, and says the figures "show the link between order cancelling and increased volatility" (p. 85).

## Limits
- The data part does not measure exchange speed at all. There is no server latency, no queue length and no message rate, so the central claim about absolute speed is argued in the theory and not tested.
- And the data come from the one venue the paper says can't produce the Figure 3 mechanism (pp. 83 to 85).
- Table 2 counts are not scaled by anything. If May 6 had more trade runs in the window, more cancellations after runs would follow mechanically, and the number of runs per day isn't given. One window per day, five days, and no measure of volatility, so I don't read Table 2 as showing a link to volatility, only that cancels soon after runs were more frequent on the crash day in that window.
- How a trade run and its stop losses were picked out of audit trail data is not described, and neither is how a cancel was judged to be at the top of the book.
- The equations stay symbolic. The per operation times φ and γ in 4.4 and 4.5 drop out of 4.6 and 4.7 without comment, and the step from "the exchange can't parallelise as much" to "the exchange must fall behind" ignores that each exchange operation can be far faster than a trader's cycle. The paper itself says exchanges usually keep up (p. 81).
- My own inference, held loosely. The window ends at 18:45:28. If that is UTC it is 2:45:28 pm EDT, which as I remember from the CFTC-SEC account of May 6 is when the E-mini's Stop Logic pause began. The paper doesn't say so and I haven't checked it against the report for this note.

## Slips I found
- Table 2's 3 to 10 ms row gives May 4 as 5443 with an excess of 35.83% (p. 84). From the printed numbers, (7,529 − 5,443)/5,443 is 38.32%. The printed percentage is exactly what a base of 5,543 gives, so I think the count has a typo. All eleven other percentages check out.
- The text says Table 2 counts cancellations "within N milliseconds" for N of 10, 3 and 1 (p. 84), which reads as nested windows, but the table rows are separate bins ("After 3 ms to 10 ms", "After 1 ms to 3 ms", "Within 1 ms").
- In Section 4.3 the matrix for the efficient net (Figure 2) has three transition columns, but the text multiplies "the Producer-Consumer matrix by the vector [0, 1, 0, 0]", the four column vector from Figure 1, and gets [1, 0, N, 1, 0] (p. 81). Starting from [1, 1, 0, 1, 0] as on p. 80, N firings of t2 leave place P3 at 1, because t2 takes and returns its token there, so P3 should not be 0. My count is [0, 1, N, 1, 0], or [1, 1, N, 1, 0] with a new order waiting.
- The p. 80 text calls the arc pair between t2 and P3 "the standard Petri Nets notation for a 'sink'". As far as I know a place joined to a transition in both directions is usually called a self loop or side condition. I'm not a Petri net specialist, so this is a mild point.
- "Transaction" is written for "transition" several times (pp. 79, 81).
- Nanex's window from 2:44:45 to 2:46:29 pm is called "the two minutes" (p. 82). It is 1 minute 44 seconds. In the same sentence, an average delay of over 10 seconds for 1,665 securities sits next to "an average of 5 seconds for the others", and I can't tell who the others are.
- "The remaining sections of his chapter" (p. 78), likely a leftover from a longer text.
- Names differ between text and references. Friederich and Payne (2015) is "Fiederich" in the list, Labuszewski is "Labszewski", Sornette and van der Becke is "von der Becke", and the Friederich and Payne DOI prints as "jbank?n" (pp. 73, 76, 83, 86).
- Moallemi and Sağlam (2013) is cited in the text with its 2013 date but listed only as the SSRN working paper accessed in April 2014, not the Operations Research article (p. 86).

## What it means for my work (my own inference)
- It does not test the Moallemi and Sağlam closed form. It names them once, in a list of authors who, it says, take "absolute speed" to mean the speed of messages in miles per hour and treat it as unimportant next to relative speed (p. 77). That doesn't match my reading of their paper, where the whole cost comes from one trader's own delay between deciding and arriving, with no competitors in the model (my M&S note, p. 1071). I don't have their text open to check whether they use the words absolute and relative anywhere, so I hold this lightly. My "no direct test found in my search" stands.
- The "latency" here is a different thing from mine. It is the time the venue takes to process orders under load, not a trader's delay. There are no prices over the delay, no spread and no fills of a trader's order, so nothing in it maps onto r = σ√Δt/δ, and none of its numbers can serve as a benchmark for 02.
- What I take from it is a caution about my delay model. The venue's own processing time is not fixed. It should grow when message traffic is heavy, and heavy traffic tends to come with high volatility, which is when r is largest. My Step 0 work uses exchange timestamps, and the replay as planned adds a fixed Δt on the trader's side. On a stress day, part of the delay a real order faces would sit inside the venue and vary, and my replay won't see it. Worth one line in the limits of 02, not a change to the plan.
- In Table 2 the May 6 excess is on average largest within the first millisecond after a run (about 90% across the four comparisons, against about 75% for 1 to 3 ms and about 25% for 3 to 10 ms, my averages of the printed percentages in Table 2, p. 84), 1 ms being my shortest delay. If that holds more widely, a delayed order arriving even 1 ms after a run on a stress day meets a book that has already thinned near the touch. The replay sees that through the recorded book anyway, since it's in the data. One market, one window, five days, so this is a hint and nothing more.
- No change to the 02 plan.

## Used in
02 literature check (no preregistration yet).
