# Stoikov & Waeber (2016), Reducing Transaction Costs with Low-Latency Trading Algorithms

## Citation
Sasha Stoikov and Rolf Waeber. *Reducing transaction costs with low-latency trading algorithms*. Published in Quantitative Finance 16(9), 2016. I read the SSRN preprint dated September 16, 2015 (SSRN 2661618), 14 pages. Page numbers in this note are from it.

Companion talk read alongside it. Sasha Stoikov, *Time is Money. Estimating the Cost of Latency in Trading*, Cornell University, slides dated April 16, 2015, 61 slides. Where a point comes only from the talk, I say "talk" and give the slide.

## Reading depth
I read the preprint all the way through, every section, figure and table and the reference list. I went through every slide of the talk, charts and tables included. I didn't redo their calculations beyond the few checks I mention below. Values I quote from charts are read by eye, so treat them as approximate.

## Core idea
A trader must sell one lot within a short window T using market orders only. The top of book imbalance, bid size over bid plus ask size, predicts the next price move. With latency L the order fills at the bid L milliseconds after the decision. The paper solves when to sell as an optimal stopping problem, and calls the drop in value as L grows the cost of latency (pp. 2 to 3).

## Model and its assumptions
- The bid price and the imbalance together form a Markov process, and price changes don't depend on the price level (p. 4).
- The imbalance is cut into 10 decile states. Prices are in ticks. The spread is assumed to be one tick, and periods with a wider spread are filtered out (pp. 6, 8).
- The value of waiting is solved by a Bellman recursion on the imbalance states. The payoff of trading now is the mean bid change over the next L milliseconds given the current state (pp. 7 to 8).
- Proposition 2.1 says value can't rise with latency, since a fast trader can always add delay (p. 6).
- Market orders only. The authors chose this so the backtest needs only Level I quotes and makes no assumption about passive fills (p. 2).
- Price impact is handled by forcing every strategy to trade exactly one lot per interval T (p. 10).

## Data
- Paper. 5 year on the run US Treasury notes on eSpeed, Level I quotes and trades, 10:30 to 15:00, first 10 trading days of July 2010, millisecond stamps. Spread almost always one tick (1/128 of a dollar), tick notional $78 (pp. 8, 11).
- Talk, imbalance section only. Consolidated TAQ quotes from WRDS for QQQQ, XLF and JPM, first five trading days of 2010, split by NASDAQ, NYSE and BATS (talk slides 24 to 28). This part comes from Avellaneda, Reed and Stoikov (2011), not from the latency paper.

## Methods
- Transition matrix, payoff functions and value function estimated per day with a 100 ms step, chosen after trying several steps (p. 9). Up and down moves treated as symmetric to avoid trend days biasing the estimates (p. 9).
- Out of sample check. The trade region fitted on day k is backtested on day k plus 1, and the saving against a TWAP seller that trades at fixed times is compared with the model's value (pp. 10 to 11, Figure 5).

## Main results
- Table 1 (p. 12), saving over TWAP in fractions of the spread.

| T | L = 1 ms | 100 ms | 1000 ms | 5000 ms |
|---|---|---|---|---|
| 10 s | 0.20 | 0.17 | 0.11 | 0.05 |
| 1 min | 0.32 | 0.26 | 0.17 | 0.07 |
| 5 min | 0.33 | 0.35 | 0.18 | 0.07 |

- At T = 1 min, going from 1 s to 1 ms latency raises the saving from 0.17 to 0.32 of a spread, which the authors value at $3,580.20 and $6,739.20 a day for 270 one lot trades (pp. 11 to 12). I checked both products.
- Figure 5 (p. 11) shows the model value and the out of sample saving moving together across days at each latency, at a 1000 ms step. There are nine day pairs per latency.
- The talk's slide 51 shows the drift of the bid after a quote, by imbalance decile, levelling off at around 0.2 of a spread over long horizons.

## Limits
- One asset, ten days, one venue. The authors themselves list other assets and wider spreads as future work (p. 12).
- The 5 min row breaks the paper's own Proposition 2.1, with 0.35 at 100 ms above 0.33 at 1 ms. Table 1 comes from data, so I read this as sampling noise, but the paper doesn't comment on it.
- No standard errors on Table 1.
- Market orders only. The cost measured is lost timing value on a signal, not the passive order cost Moallemi and Sağlam model.
- Small slips. The Table 1 caption says "percentages of the minimum bid ask spread" but the values are fractions (p. 12). The text points to "Figure 3" for the model against backtest comparison, which is Figure 5 (p. 11). Figure 3's caption describes 1 second transitions while the method fixes a 100 ms step (pp. 6, 9). In the talk, the no trade region on slide 56 is written with V less than G, the reverse of the paper's definition (p. 5), and slide 54 uses a 10 s step and 20 states where the paper uses 100 ms and 10.

## What it means for my work (my own inference)
- It is a test of how a latency cost scales with delay on real quotes, but on a different trader. It doesn't test the Moallemi and Sağlam closed form, and it has no σ√Δt over spread variable.
- My own arithmetic on Table 1, T = 1 min. The loss against 1 ms is 0.06 at 100 ms and 0.15 at 1000 ms, a ratio of 2.5 where a square root law would give 3.16. That's one asset, no error bars, and a different policy, so it is a hint at most.
- The decision to use only market orders, so the backtest needs no fill model, is the same trade off I face. My 02 plan replays a passive peg, which needs the queue rules from 01.
- It confirms the imbalance signal decays within about a second on a one tick market, which matters for anyone replaying a peg on one tick crypto books.

## Used in
02 literature check (no proposal folder yet).

## Open questions
- Would the 2.5 ratio hold on other assets, with standard errors?
- Does the published 2016 version change Table 1 or fix the slips above? I have only the preprint.

## Version check, 2026-12-03
I looked for a free copy of the published article, Quantitative Finance 16(9):1445 to 1451, doi:10.1080/14697688.2016.1151926. Taylor and Francis offers it only by subscription or purchase, Unpaywall lists only the SSRN preprint, and the author's site and RePEc point to the same preprint. The two files in Sohan's Drive folder are byte for byte the preprint and the talk I already read. So the published version is still unread, and "Does the published 2016 version change Table 1 or fix the slips above?" stays open. Reading depth unchanged.
