# Stoikov & Waeber (2016), Reducing Transaction Costs with Low-Latency Trading Algorithms

## Citation
Sasha Stoikov and Rolf Waeber. *Reducing transaction costs with low-latency trading algorithms*. Quantitative Finance 16(9):1445 to 1451, 2016, [doi:10.1080/14697688.2016.1151926](https://doi.org/10.1080/14697688.2016.1151926). Received 2015-09-19, accepted 2016-01-28, published online 2016-03-14.

Version read. The published article, 7 pages of text plus a publisher copyright page, read in full on 2026-12-03. Before that I had read only the SSRN preprint dated September 16, 2015 (SSRN 2661618), 14 pages. Page numbers in this note are the journal's (pp. 1445 to 1451) unless I mark them as preprint. What changed between the two is in its own section near the end.

Companion talk read alongside it. Sasha Stoikov, *Time is Money. Estimating the Cost of Latency in Trading*, Cornell University, slides dated April 16, 2015, 61 slides. Where a point comes only from the talk, I say "talk" and give the slide.

## Reading depth
I read the published article all the way through on 2026-12-03, every section, all five figures, Table 1, the footnotes and the reference list. I read it side by side with the preprint I had read earlier, section by section, and compared every equation, every number, every figure and every caption between the two. I didn't compare them word by word, so small copy edits beyond the ones I list below may exist. I went through every slide of the talk earlier, charts and tables included. I didn't redo their calculations beyond the few checks I mention below. Values I quote from charts are read by eye, so treat them as approximate.

## Core idea
A trader must sell one lot within a short window T using market orders only. The top of book imbalance, bid size over bid plus ask size, predicts the next price move. With latency L the order fills at the bid L milliseconds after the decision. The paper solves when to sell as an optimal stopping problem, and calls the drop in value as L grows the cost of latency (pp. 1445 to 1446).

## Model and its assumptions
- The bid price and the imbalance together form a Markov process, and price changes don't depend on the price level (assumptions (i) and (ii), p. 1446).
- The imbalance is cut into 10 decile states. Prices are in ticks. The spread is assumed to be one tick, and periods with a wider spread are filtered out (pp. 1447 to 1448).
- The value of waiting is solved by a Bellman recursion on the imbalance states. The payoff of trading now is the mean bid change over the next L milliseconds given the current state (equations 5 to 9, pp. 1447 to 1448).
- Proposition 2.1 says value can't rise with latency, since a fast trader can always add delay (p. 1447).
- Market orders only. The authors chose this so the backtest needs only Level I quotes and makes no assumption about passive fills (p. 1445).
- Latency is a fixed known constant, taken in the range 0 to 5000 ms. The authors note real latency isn't constant and may move with volatility (p. 1445).
- Price impact is handled by forcing every strategy to trade exactly one lot per interval T (p. 1449).

## Data
- Paper. 5 year on the run US Treasury notes on eSpeed, Level I quotes and trades, 10:30 to 15:00, first 10 trading days of July 2010, millisecond stamps. Spread almost always one tick (1/128 of a dollar), tick notional $78 (pp. 1448, 1450).
- Talk, imbalance section only. Consolidated TAQ quotes from WRDS for QQQQ, XLF and JPM, first five trading days of 2010, split by NASDAQ, NYSE and BATS (talk slides 24 to 28). This part comes from Avellaneda, Reed and Stoikov (2011), not from the latency paper.

## Methods
- Transition matrix, payoff functions and value function estimated per day with a step δ = 1000 ms, chosen after trying several steps (p. 1448). The preprint gave 100 ms here (preprint p. 9). See the section on the published version.
- Up and down moves treated as symmetric to avoid trend days biasing the estimates (p. 1449).
- Out of sample check. The trade region fitted on day k is backtested on day k plus 1, and the saving against a TWAP seller that trades at fixed times is compared with the model's value (equation 10, pp. 1449 to 1450, Figure 5).

## Main results
- Table 1 (p. 1450), saving over TWAP in fractions of the spread. Same values in the preprint and the published version.

| T | L = 1 ms | 100 ms | 1000 ms | 5000 ms |
|---|---|---|---|---|
| 10 s | 0.20 | 0.17 | 0.11 | 0.05 |
| 1 min | 0.32 | 0.26 | 0.17 | 0.07 |
| 5 min | 0.33 | 0.35 | 0.18 | 0.07 |

- At T = 1 min, going from 1 s to 1 ms latency raises the saving from 0.17 to 0.32 of a spread, which the authors value at $3,580.20 and $6,739.20 a day for 270 one lot trades (p. 1450). I checked both products. The abstract's "approximately 1/3 of the spread per share" at about 1 ms is the 0.32 and 0.33 cells (pp. 1445, 1450).
- Figure 5 (p. 1449) shows the model value and the out of sample saving moving together across days at each latency. Its title says T = 1min and dt = 1000ms. There are nine day pairs per latency.
- Figure 2 (p. 1447) shows the expected bid change over L by imbalance decile. It is flat at 1 ms, steepens with L, and the 5000 and 30000 ms curves sit almost on top of each other, reaching roughly plus or minus 0.35 of a spread at the end deciles.
- The talk's slide 51 shows the drift of the bid after a quote, by imbalance decile, levelling off at around 0.2 of a spread over long horizons.

## Limits
- One asset, ten days, one venue. The authors themselves list other assets and wider spreads as future work (p. 1450).
- The 5 min row breaks the paper's own Proposition 2.1, with 0.35 at 100 ms above 0.33 at 1 ms. Table 1 comes from data, so I read this as sampling noise, but neither version comments on it.
- No standard errors on Table 1, in either version.
- Market orders only. The cost measured is lost timing value on a signal, not the passive order cost Moallemi and Sağlam model.
- Small slips, with what the published version did to each.
  - Not fixed. The Table 1 caption still says "percentages of the minimum bid ask spread" but the values are fractions (p. 1450). The text next to it says the values are "fractions of the tick size" (p. 1450), and the abstract says spread. With a one tick spread these are the same thing, but the three labels still don't match.
  - Fixed. The preprint pointed to "Figure 3" for the model against backtest comparison (preprint p. 11). The published text points to figure 5 (p. 1450).
  - Fixed. In the preprint, Figure 3's caption described 1 second transitions and Figure 5's title said dt = 1000ms while the method fixed a 100 ms step (preprint pp. 6, 9, 11). The published method says δ = 1000 ms (p. 1448), so the caption, the title and the text now agree.
  - Fixed. The preprint wrote the trade region over (x, t) and the optimality condition as V(I_t, t), while the value function was v(t, x) (preprint p. 5). The published version writes both regions and the condition with (t, x) and v^L throughout (p. 1447).
  - Fixed. "Constrained to trade once time interval" (preprint p. 10) now reads "trade exactly once in a time interval" (p. 1449).
  - Unchanged and small. Proposition 2.1 takes x in R though the imbalance lives in [0, 1] (p. 1447).
  - New and cosmetic. The Figure 4 caption now says the trade regions are black and the no trade regions white (p. 1449). In the copy I hold the no trade region is pale blue. The preprint's caption said red and blue, which matched its figure.
- In the talk, the no trade region on slide 56 is written with V less than G, the reverse of the paper's definition (p. 1447), and slide 54 uses a 10 s step and 20 states where the published paper uses 1000 ms and 10.

## What it means for my work (my own inference)
- It is a test of how a latency cost scales with delay on real quotes, but on a different trader. It doesn't test the Moallemi and Sağlam closed form, and it has no σ√Δt over spread variable.
- My own arithmetic on Table 1, T = 1 min. The loss against 1 ms is 0.06 at 100 ms and 0.15 at 1000 ms, a ratio of 2.5 where a square root law would give 3.16. That's one asset, no error bars, and a different policy, so it is a hint at most. The published Table 1 is the same, so this stands.
- The decision to use only market orders, so the backtest needs no fill model, is the same trade off I face. My 02 plan replays a passive peg, which needs the queue rules from 01.
- On a one tick market most of the timing value goes within about a second. At T = 1 min about half the saving is gone by 1000 ms (0.32 to 0.17, Table 1), though Figure 2 shows the expected bid move itself keeps growing until about 5 s (p. 1447). That matters for anyone replaying a peg on one tick crypto books.

## Used in
02 literature check (no proposal folder yet).

## Open questions
- Would the 2.5 ratio hold on other assets, with standard errors?
- Which step δ produced Table 1? The published text, Figure 3 and Figure 5 all say 1000 ms, so I take 1000 ms as the step used, and the preprint's 100 ms as the slip. That is my reading. Neither version says so.
- Answered 2026-12-03. The published version doesn't change Table 1 or any number. It fixes the figure reference and the step size mismatch, but not the Table 1 caption (see below).

## Published version, read 2026-12-03
Earlier on 2026-12-03 I couldn't find a free copy. Taylor and Francis offers it only by subscription or purchase, Unpaywall lists only the SSRN preprint, and the author's site and RePEc point to the same preprint. Later that day I got the published PDF and read it in full.

What stays the same.
- Every number. Table 1 cell for cell, the $78 tick notional, 270 minutes, $3,580.20 and $6,739.20, 1/128 of a dollar, M = 10, the 10:30 to 15:00 window, the first 10 trading days of July 2010, the 0 to 5000 ms latency range and the 1/3 of the spread at about 1 ms (pp. 1445 to 1450).
- The model, equations 1 to 10, Proposition 2.1 and its argument, the backtest design and the future work list.
- Figures 1, 2, 3 and 5 look the same as in the preprint, axis values and point clouds included. Figure 4 has the same regions in new colours.

What changed.
- The step δ is 1000 ms, where the preprint said 100 ms (p. 1448, preprint p. 9). This is the one change that touches the method.
- Assumption (ii) is renamed. The preprint called it "periodicity in the price dynamics" (preprint p. 4). The published version drops that word and just states that the price change over δ, together with the imbalance, is independent of the price level (p. 1446). The formula is the same in both. Section 3 then cites assumption (ii) instead of "the periodicity assumption" (pp. 1447 to 1448). Same assumption, clearer wording.
- Notation is tidied. v and g carry the superscript L in equation 4 and after (p. 1447), the trade region is D rather than D^L in Section 4.2 (p. 1449), and the symmetric estimation sentence names G^δ where the preprint had G^d (p. 1449).
- New pointers in the text. Section 3 now says Figure 3 shows the imbalance transition matrix with M = 10 (p. 1447), and Section 4.1 now says Figure 4 shows the trade regions for different latencies (p. 1449).
- Section 4.3 now cites figure 5 instead of Figure 3 (p. 1450), and the 1 ms saving now reads "$6,739.20 on average per day" (p. 1450).
- The conclusion drops the comparison to exercising an American option and says the problem becomes an optimal stopping problem that, under the Markov assumption, splits the state space into a trade and no trade region (p. 1450). The American option comparison is still in the introduction (p. 1446).
- The payoff g^L is described as the payoff of delaying "a sell order" rather than "a trade" (p. 1447).
- Smaller things. The corresponding email changed, footnotes are renumbered, the Avellaneda, Reed and Stoikov reference gains its volume and pages (1, 35 to 43), and a disclosure statement is added (pp. 1445, 1450 to 1451).

Reading depth now. The published article in full, every figure and the table, compared with the preprint section by section and number by number, plus the talk. Page numbers are the journal's.
