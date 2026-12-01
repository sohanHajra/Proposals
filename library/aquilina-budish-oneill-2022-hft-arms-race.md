# Aquilina, Budish & O'Neill (2022), Quantifying the High-Frequency Trading "Arms Race"

## Citation
Matteo Aquilina, Eric Budish and Peter O'Neill (2022). *Quantifying the High-Frequency Trading "Arms Race"*. Quarterly Journal of Economics 137(1):493-564. [doi:10.1093/qje/qjab032](https://doi.org/10.1093/qje/qjab032).

Read in the BIS working paper version, BIS Working Papers No 955, August 2021, dated July 2021 on its title page, 102 pages with the online appendices A to F bound in. [Public link](https://www.bis.org/publications/working-paper-955-quantifying-high-frequency-trading-arms-race.pdf). The acknowledgements already thank the QJE co editor and four referees, so I expect it to be close to the published text, but I have not compared the two yet. Page numbers in this note are the working paper's own. I write "p." for the main text (pp. 1 to 53) and "app p." for the online appendix, which restarts at 1.

## Reading depth
I read the working paper all the way through, main text, footnotes, every table and chart, the reference list and all six appendices. I followed the algebra in Appendix F.2 and F.3 step by step and it works. I checked the sums I could check by hand (the spread decompositions, the back of envelope in footnote 33, the regression arithmetic for 10%, 13% and 25% volatility days, the taker and provider matrix against the firm group shares). Values I give from charts are my reading of them and approximate. I have not seen the QJE version, the earlier FCA Occasional Paper 50 version, or the code.

## Core idea
Exchange message data show the requests that fail, a too late cancel or an IOC that finds nothing, which order book data never show. With the losers visible, a latency arbitrage race can be seen directly. The paper finds races at the London Stock Exchange, measures how fast they are, who wins them and what they are worth, and turns that into a tax on liquidity (pp. 3 to 6).

## Data
- Every inbound and outbound message for the FTSE 350 at the LSE, 44 trading days from August 17 to October 16, 2015, with September 7 dropped for corrupt data, so 43 days, about 15,000 symbol days and about 2.2 billion messages. Obtained by the FCA under Section 165 of the Financial Services and Markets Act (pp. 4, 7).
- Timestamps come from one hardware clock on an optical tap outside the exchange firewall, to 100 nanoseconds, treated as accurate to the microsecond. Participants never see them (p. 9, Figure 2.1 on p. 8).
- Volatility for the extrapolations comes from Thomson Reuters Tick History; global volume from the World Federation of Exchanges (pp. 30, 43 to 44).

## Methods
- A race is two or more UserIDs acting on the same symbol, price and side, with at least one take, at least one success and at least one fail, all within the "information horizon" (pp. 12 to 15).
- The information horizon is the first message's own matching engine latency plus the fastest observed reaction time, 29 microseconds, capped at 500 microseconds. The 29 splits into about 17 microseconds of reaction to a private message and about 12 of lag between private messages and the public feed (p. 15, app pp. 2 to 4, Figures A.1 and A.2). Its median is 186 microseconds (app p. 20).
- Race profit is the race price against the midpoint 10 seconds later, with horizons from 1 ms to 100 s as checks. Fees are left out on purpose (p. 24, footnote 27).
- Latency arbitrage tax is daily race profit over daily volume (p. 27). The spread decomposition and the implied cut in liquidity cost under frequent batch auctions come from the Budish, Lee and Shim (2019) spread equations (pp. 30 to 35, app pp. 41 to 45).
- Sensitivity runs vary every part of the race definition, with fixed windows from 50 microseconds to 3 ms (Section 5, Appendix C). A Poisson benchmark gives the races expected by chance (Table 4.5).

## Main results
- Races per day for the average FTSE 100 symbol are 537, about one a minute; 70 for the FTSE 250 (Table 4.1, p. 17).
- The first success beats the first fail by 5 to 10 microseconds at the mode. The FTSE 100 mean is 81 microseconds and the median 49; the full sample mean is 79 and the median 46. About 4% of the time the message that arrived second wins, because gateways add random delay (Figure 4.1, Table B.2, p. 18).
- Races take about 0.04 seconds of a symbol's day but hold 22% of FTSE 100 volume and 21% of trades (Table 4.2, p. 18).
- The top 3 firms win about 55% of races and lose about 66%; the top 6 win 82% and lose 87% (full sample, Figure B.1). Four of the top six mostly take; firms outside the top six supply 58% of the liquidity taken in races (Figure 4.3, Table 4.4).
- Expected chance races are tiny next to the real count, for example 3.55 two message clusters within 500 microseconds a day for a FTSE 100 symbol against 537 races (Table 4.5).
- The average FTSE 100 race is worth 0.48 ticks, 1.20 basis points, about GBP 2. The median race at 10 s is worth zero (Table 4.6). Mean profit builds with the mark out, 0.31 bp at 1 ms, 0.68 at 10 ms, 0.83 at 100 ms, 1.01 at 1 s, 1.20 at 10 s, then flat (Table 4.7).
- About 20% of races lose money at 100 ms, 22% at 1 s and 29% at 10 s, while 86% have moved the mid the racers' way within 10 ms (Table D.1).
- The tax is 0.42 bp on all volume and 0.53 bp on non race volume (Table 4.9). Profit tracks volume with an R² of 0.81 (Figure 4.5, Table 6.1).
- Race price impact is 31% of all price impact and 33% of the effective spread. Liquidity providers' realised spread is -1.83 bp in races and +0.23 bp outside them (full sample, pp. 31 to 32). Fast and slow providers do about equally badly in races, -1.70 against -1.93 bp, although fast firms try to cancel about five times as often (Table 4.11).
- Removing latency arbitrage would cut the cost of liquidity by 16.7% (Table 4.12).
- Over the chosen sensitivity scenarios the tax runs from 0.20 to 0.74 bp and the cut from 7.0% to 41.6% (Table 5.1). The authors call the choice of scenarios "somewhat subjective" (p. 38).
- About GBP 60 million a year in the UK and about $5 billion a year in global equities in 2018, range $2.3 to $8.4 billion; $7.0 billion in 2020 (Tables 6.2, 6.3, E.2).

## Limits
- One exchange, nine weeks, 2015. Off exchange and other venue trades are not seen, which is also why firm level realised profits are not used (footnote 28).
- Every number depends on the race window. At a consistent definition the tax goes from 0.20 bp at 50 microseconds to 0.81 bp at 3 ms (Table C.1). Races where the losers see they are late and send nothing are missed (p. 36).
- Profit is marked to the midpoint, not to what firms actually earned.
- The global figures scale the London tax by other markets' volume and volatility with no adjustment for market structure, dark pools or auctions (p. 43).
- Spreads in this paper are half spreads (app p. 14).
- Small slips I found. Appendix F.2 calls the decomposition "equation (5.3) in the text" where this version numbers it (4.3) (app p. 44). The main text says races with a cancel inside 3 ms come to "about 85% of the number of races" (p. 38), but Table C.5 gives 381 of 537, about 71%, and only the tax and the cost cut are near 85%. The introduction gives win and loss shares for the full sample and Section 4.2 gives them for the FTSE 100 without saying the samples differ (66% against 63% for top 3 losses), and the mean race length appears as 79 and as 81 microseconds for the same reason. Table 6.3 names SENSEX for India and Table E.2 names NIFTY 50.

## What it means for my work (my own inference)
- It is not a test of the Moallemi and Sağlam closed form and does not cite that paper. There is no trader level latency, no σ over spread and no square root of the delay anywhere in it. My "no direct test found in my search" stands.
- It measures the cost that Moallemi and Sağlam leave out on purpose, a stale quote being picked off. A resting quote caught by a race lost about 0.3 bp within 1 ms and about 1.2 bp by 10 s for FTSE 100 stocks in 2015, and the providers' realised spread in races was already about -1.3 bp at 100 ms (Tables 4.7 and B.13).
- Their races finish in microseconds. My shortest delay is 1 ms, slower than almost every race they record. At every delay I test, the trader I model can only be the one picked off, never one of the racers.
- My replay draft says a resting order fills when a trade reaches its price but does not say at what price. In a real book a quote the market runs through is filled at its own limit, which is exactly what this paper measures. In the Moallemi and Sağlam model a crossed order fills at the bid, which is kinder to the trader. I want the fill price written down before any data is opened.
- Table C.1's count of races grows roughly like the square root of the window up to about 500 microseconds and then flattens. That is about how races are detected, not about what latency costs a trader, so I don't treat it as support for square root scaling.

## Still to do
- Compare with the QJE version when I have it, starting with the slips above and the page numbers.

## Used in
- [02-cost-of-latency-curve](../02-cost-of-latency-curve/), literature check, and as the source for the size of the stale quote loss that the model leaves out.
