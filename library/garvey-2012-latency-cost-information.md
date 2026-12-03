# Garvey (2012), Latency Cost and Information

## Citation
Ryan Garvey (2012). *Latency Cost and Information: Does Speed Matter for All Market Participants?* Journal of Trading 7(1):62-73. [doi:10.3905/jot.2012.7.1.062](https://doi.org/10.3905/jot.2012.7.1.062).

Version read. The author's final manuscript dated September 2011, 27 pages, the version sent to the journal before copyediting. Professor Garvey kindly shared it on 2026-11-30, since the journal is no longer active. Page numbers here are from that manuscript, and the printed wording may differ slightly.

## Reading depth
Read all the way through on 2026-11-30, the text, all twenty endnotes and all seven exhibits. Exhibits 1, 3, 4 and 6 are bar charts, so values I quote from them are read off the bars and approximate. The regression tables in Exhibits 5 and 7 are quoted as printed. I did not check any of the cited papers.

## Core idea
Latency cost here is the gap between the price a trader saw when deciding to trade and the price they got. For a marketable buy it is the share weighted execution price minus the national best offer at the moment the order was submitted, and the mirror for sells (p. 8). The question is whether traders who seem informed about future prices pay less of it than those who don't.

## Data
- Proprietary order level data from one US direct market access broker, October 7, 1999 to May 25, 2006, Nasdaq listed stocks in regular hours only (pp. 4 to 6).
- 5,150,044 orders, 4,148 stocks and 2,243 traders in Exhibit 2 (p. 22). The text says more than 5.2 million orders (p. 5), so the two counts don't quite match. 2,224,376 marketable orders carry the latency cost results.
- Quotes from Reuters tick history, stock data from CRSP. Only branch office traders are kept, so their clocks can be trusted against the market data (p. 8).
- Delays are human scale. About half of marketable orders execute within 4 seconds of the click (p. 8), and on Exhibit 1 the 75th percentile is about 10 seconds and the 90th about 37.

## Findings
- Mean latency cost is about one cent per marketable order, median zero, about $13.5 million in total on 3.8 billion shares (Exhibit 2).
- Cost rises with distance from New York, from under 1 cent within 100 miles to nearly 4 cents beyond 2,000 miles (Exhibit 3A). Across the day it is highest in the first hour, about 2 cents, lowest over midday and up again near the close (Exhibit 3B).
- Traders whose orders are followed by price moves in their favor pay less, about 1 cent a marketable order against 2 to 3.5 cents for the rest, under both sorts and all three horizons (Exhibit 4). In the regression the informed dummy is negative at the 1% level for all three horizons (Exhibit 5). Their limit orders also show a lower ex post cost five minutes after the fill, which he uses as a stand in for adverse selection (Exhibits 6 and 7).
- In the regression, deeper quotes and more trading volume go with lower cost (Exhibit 5). R² is about 7.3%.

## Limits the author states
- Exchange data can't measure latency cost, because it has no record of when a trader decided to trade (endnote 1, p. 19).
- Limit order latency cost can't be observed directly, so only an indirect adverse selection measure is given (pp. 7, 14).
- Cost from order size and hidden liquidity can't be fully separated from latency (p. 9).

## My reading
- This is not a test of Moallemi and Sağlam. It cites their 2010 working paper as the theory (p. 2) but never uses σ, δ or their ratio. Its latency cost is a slippage measure in cents on real orders at delays of seconds, closer to the shortfall I measured in 01 than to the share of the cost of immediacy that 02 tests. The two numbers should not be compared.
- Endnote 1 is the reason 02 replays a modelled trader with known decision times instead of looking for real ones. That choice means 02 measures what latency would cost that trader, not what it cost anyone in fact, and the 02 write up should say so.
- Depth and volume move cost in Garvey's regression. That fits why 02's collapse test (H2) checks depth and activity, though Garvey's cost isn't normalised by the spread, so it says nothing about whether r absorbs them.
- Moallemi and Sağlam's trader is uninformed by construction. Garvey's uninformed traders paid more, which fits their model being about the trader for whom latency matters most, but Garvey's cost is a different quantity, so this is only my reading.
- Two controls in Exhibit 5 touch the model's inputs and they point opposite ways. The percentage spread coefficient is negative (−0.20), which matches the model, where cost falls as δ grows against σ√Δt. The volatility coefficient is also negative (−0.02), which goes against it, since the model says more volatility means more cost. Both are controls in a regression on human scale delays with a cost that isn't scaled by the spread, so I read neither as evidence for or against the model.

## Not yet read
- Garvey and Wu (2010) is now read in full, see its [note](garvey-wu-2010-speed-distance-trading.md).

## Used in
02-cost-of-latency-curve. Literature review, as an empirical study of latency cost on real orders. It does not change the finding that no direct test of the closed form turned up in my search.

## Version check, 2026-12-03
I looked for a free copy of the printed article, Journal of Trading 7(1):62 to 73, doi:10.3905/jot.2012.7.1.062. Unpaywall finds no open copy, and I have no copy of the printed article. The printed version stays unread. Reading depth unchanged.
