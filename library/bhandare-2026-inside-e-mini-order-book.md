# Bhandare (2026), Inside the E-mini Order Book

## Citation
QuantDB Research (2026). *Inside the E-mini Order Book. One session of the June 2026 S&P 500 future, rebuilt from every order message*. Research note dated 11 December 2026. I read the 23 page paper format PDF, [es-microstructure-paper.pdf](https://www.adityabhandare.com/research/reports/es-microstructure-paper.pdf). The same text is also a 21 page [newsletter PDF](https://adityabhandare.com/research/reports/es-microstructure.pdf) and a [web page](https://adityabhandare.com/research/reports/es-microstructure), with a companion primer, *How a Market Really Trades*, on the same day's data.

The note itself names no person. QuantDB is the name of a project on Aditya Vijay Bhandare's personal site, which describes it as his own solo build ([projects page](https://adityabhandare.com/projects)), the web pages call the note a research note by him, and the primer page says it is personal research and not his employer's view. So I cite it under his name. It is self published, with no DOI, and I found no SSRN or arXiv copy when I searched on 2026-12-27. It isn't peer reviewed. Grey literature, and one trading day.

## Reading depth
I read the paper format PDF all the way through on 2026-12-27, all 23 pages, every table and figure and both appendices. I put the newsletter PDF and the web page next to it and they carry the same text and numbers, plus a bottom line box at the top. I read the primer through as well. I haven't read Cont, Kukanov and Stoikov (2014), so I can't check what the note says about it.

What I checked. The volume shares in Table 4 against contracts an hour times hours in each part of the day (4, 15, 15, 42, 19 and 5%, all match). The range, (6673.50 − 6572.75)/6650.50 is 1.5%. Half spread 0.67 ticks times $12.50 is $8.37. Effective half spread against realised plus impact at 0 and at 1 ms (0.23 plus 0.43 is 0.66 against 0.67, rounding). 2,611/13.5 is 193 queues, 1.48/1.10 is 35% more volatility, 0.25/6621 is 0.38 bp, and 1,937,818 contracts at about 6621 points and $50 a point is about $642 bn. Cancels per market order come to 9.4 from 81% of 7,247,059 over 622,978 aggressor events, against 9.5 printed, which the rounding of 81% covers. A 0.09 tick loss is $1.13, so the printed $1.16 means about 0.093 tick before rounding.

What I couldn't check. Anything that needs the data or the code. Neither is public. The note gives a code commit and module names (Table A1, p. 19) but no link, and the author's GitHub account showed no public repositories on 2026-12-27. The output files every number is traced to (Appendix B) aren't posted either. So every number here is as printed. There are no confidence intervals or standard errors anywhere in the note.

## Core idea
Rebuild the full order book of one futures contract for one session from every market by order message, check the rebuilt book against itself, then describe the day. Spreads, depth, order lifetimes, fills by queue position, trade signs, order flow imbalance, realised spread and noise. It is description of one day, not a test. Nothing is registered in advance.

## Data
- Databento's copy of CME Globex, dataset GLBX.MDP3, schema mbo, parent symbol ES.FUT, two daily files, 2026-04-06 and 2026-04-07 (Table A1, p. 19). Only ESM6 is studied, 90.3% of the messages (p. 3).
- The session for trade date 7 April 2026, 18:00 ET on 6 April to 17:00 ET (p. 3). One contract, one session, 18,277,193 messages in 15,219,265 events (Table 1, p. 3). A range of 1.5%, which the author calls ordinary (p. 5).
- Book measures start at 20:00 ET, the first snapshot in the files (midnight UTC), since the download began two hours before it (p. 4). Trade counts keep the first two hours.
- Terms of use. The note says nothing about a licence, and no raw data or output files are posted. I haven't checked Databento's or CME's terms on what could be shared.

## Method, as far as the note says
- *Clock:* CME's matching engine time, `ts_event` (Table 2, p. 4). Databento's receipt time is used only for the vendor's delay, a median 95 µs after the engine and 982 µs at the 99th percentile (p. 3). Every measure is taken at the end of an exchange event, when the book is consistent (p. 3).
- *Order life:* From entry to leaving the book, filled or cancelled (Table 5 note, p. 9). Orders added between 20:00 and 17:00, snapshot orders left out since their entry time is unknown (Figure 3 caption, p. 9). One order id counts as one order and CME keeps the id through modifications (Table 2), so a life runs across modifies, price changes included, and an order cancelled and sent again counts as two. How orders still resting at 17:00 are handled isn't said.
- *Order flow imbalance:* The Cont, Kukanov and Stoikov contribution at each change of the best quotes, equation (1) on p. 11, summed over 10 s intervals. Inside each 30 minute window one regression of the 10 s mid change on the summed imbalance, and the headline is the median R² across windows (p. 11, Table 4 note, Table A1). The same is done with trade imbalance. The note doesn't say whether there is an intercept, whether windows start at 18:00 or 20:00, whether intervals with no change are kept, and how trade imbalance is signed. Figure 6 is in ticks. The R² isn't scaled by depth. Depth comes in separately, as the per window slope regressed on the window's average depth in logs, slope −0.95 (Figure 7, p. 13).
- *Realised spread:* Volume weighted over all aggressor events after the snapshot, signed mid move from before the trade to each horizon, 0 and 1 ms up to 5 min on the exchange clock (Figure 8, p. 14). No fees or rebates (p. 14).
- *Queue position:* Share of orders that traded at least once, by the contracts resting at their price when they arrived, for orders that joined the best or improved it (Figure 4, p. 10). No controls.

## The headline claims against the text
| Claim | Where | What the text says |
|---|---|---|
| 18,277,193 CME market by order messages, ESM6, session ending 2026-04-07, one contract and one session | Abstract p. 1, p. 3, Table 2 p. 4, Table A1 p. 19 | As stated |
| 81% of 7,247,059 orders cancelled unfilled | p. 8 | As stated, for orders added after the 20:00 snapshot. The primer drops "after the snapshot" |
| Half of cancels under 86 ms | p. 9 | The median life of orders cancelled with no fill is 86 ms. 14% went within 1 ms and 77% within 1 s |
| Order flow imbalance explains a median 88% of 10 s price changes, trades 44% | Abstract p. 1, p. 11 | As stated, a median over 30 minute windows. The newsletter's bottom line and the web page drop "median". Pooled over the US cash session the R² is 79% (Figure 6, p. 12), and the medians by part of the day run from 56% to 92% (Table 4, p. 6) |
| Queue position and fills | pp. 9 to 10 | 33% filled behind 1 to 2 contracts, falling to 14% behind 21 to 50, then 26% for the 18,385 orders behind more than 50, which the author sets aside as rare. 49% for orders that improve the price |
| Providers lose about 0.09 tick within a second, $1.16 a contract | Abstract p. 1, p. 13 | As stated, realised half spread at 1 s. It is −0.07 tick already at 1 ms, which is why Section 10's title says within a millisecond |

## Where the note says more than it measured
- The abstract and conclusion say queue position, not the spread, decides who earns (pp. 1, 18). The note measures fill shares by queue position and one realised spread averaged over all orders. It doesn't measure realised spread or markout by queue position, so the front against back story on p. 14 is reasoning, not a result.
- "This is why trading firms invest in speed" (p. 10) is a reading, not something the day shows.
- The fill shares by queue position mix where an order stood with what its owner chose. An order behind a long queue may simply be pulled sooner. My reading, not in the note.
- The 95 µs vendor delay is called "the delay a fast trader near the exchange would also face" (p. 3). It is Databento's receipt time. A trader's own path would differ.
- No intervals anywhere, so nothing says how much of any number is noise within the day.

## Slips I found
- The action counts in Table 1 sum to 18,276,123, which is 1,070 short of the 18,277,193 total (p. 3). Nothing says what the rest are.
- Three different aggressor counts, 617,325 (Table 3, p. 5), 622,978 (p. 10) and 650,499 trade records (Table 1, p. 3), with no word on why they differ.
- Table 2 says a wrong clock would shift durations by a feed delay "the same for all messages" (p. 4), next to a median of 95 µs and a 99th percentile of 982 µs on p. 3. It doesn't touch the lifetimes, which use the exchange clock throughout.
- In Figure 3 filled orders leave sooner than cancelled ones below about 3 ms (my read of the chart). The primer says filled orders "were the ones that stayed", which holds only for the medians.

## How it bears on my work
Different asset, venue and period, one day, and no latency is varied. So it is context for 01, not evidence for or against any 01 number. The ES tick is about 0.38 bp of price, against about 0.013 bps for BTCUSDT.

- *The 1 ms floor in 01.* On this ES day 14% of cancels and 61% of two tick gaps happen inside a millisecond (pp. 9, 7), 51% of US session market orders arrive within 1 ms of the last one (p. 10), and the realised spread is already negative at 1 ms (p. 13). A lot happens below 01's whole millisecond stamps, so a 1 ms baseline isn't fast next to the fastest traders. That fits 01's limit that nothing below 1 ms is resolvable and its no race limit, in direction only.
- *Queue rules.* On a real first in, first out book with order ids, fill share falls with queue ahead (Figure 4). In 01 the cancellation rule moved the fill level a great deal and the slope on delay hardly at all, so this backs the level part in a general way. It doesn't say where in the queue cancels land, so it can't help choose between 01's front, random and back rules. 01's LOBSTER count, cancels toward the back, has no counterpart here.
- *Tie flip.* CME stamps are in nanoseconds and the note measures at event ends, so ties of the kind 01's flip was for don't arise there. Context only.
- *H5, the fixed price order.* The note's point that a resting order is a free option others take when the price is about to move through it (p. 8), and that two tick gaps close in a median 285 µs (p. 7), fit my reading that H5's falling cost comes from the race free replay. It fits, it doesn't test it.
- *The signal and markouts.* Queue imbalance at the touch called the next mid move 87% against 12% of the time (Figure 10, p. 15), and the author says the move is no bigger than the spread. That is the same kind of signal as 01's and the same caution 01 gives, that a direction call isn't a profit test. After 1 ms the realised spread moves little out to 10 s (about −0.07 to −0.11 tick, my read of Figure 8), while 01's signal cost keeps growing with log delay to 500 ms on Binance. Those are different quantities, a resting side's markout against a taker's delay cost, so this isn't a contradiction.
- *02.* The cancel lifetimes span 02's grid of 1 to 500 ms. If books in 02 turn over anything like this, most of the queue standing at decision time is gone by the longer delays, so the cancellation rule would weigh more there than at short delays. That is my inference, untested, from one ES day. Moallemi and Sağlam (2013) has no queue, so these numbers bear on the replay's queue rules, not on the closed form. 02's equity days also come from Databento, and the note's choice of the exchange clock with the receipt time kept for vendor delay is a useful reference.
