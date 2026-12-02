# Aquilina, Budish & O'Neill (2022), Quantifying the High-Frequency Trading "Arms Race"

## Citation
Matteo Aquilina, Eric Budish and Peter O'Neill (2022). *Quantifying the High-Frequency Trading "Arms Race"*. Quarterly Journal of Economics 137(1):493-564. [doi:10.1093/qje/qjab032](https://doi.org/10.1093/qje/qjab032).

Read in two versions. First the BIS working paper, BIS Working Papers No 955, August 2021, dated July 2021 on its title page, 102 pages with the online appendices A to F bound in. [Public link](https://www.bis.org/publications/working-paper-955-quantifying-high-frequency-trading-arms-race.pdf). Then, on 2026-12-01, the published QJE article, pp. 493 to 564, Advance Access 10 September 2021, open access under CC BY 4.0. The journal's online appendix is published separately. I read it later on 2026-12-01 and its numbers are the working paper's, so what I take from Appendices A to F holds for both (see "QJE online appendix, read 2026-12-01"). Page numbers in the sections above "Published version" are the working paper's own. I write "p." for the working paper's main text (pp. 1 to 53) and "app p." for its online appendix, which restarts at 1. The section "Published version, read 2026-12-01" gives QJE pages, written "QJE p.", and a list mapping one to the other.

## Reading depth
I read the working paper all the way through, main text, footnotes, every table and chart, the reference list and all six appendices. I followed the algebra in Appendix F.2 and F.3 step by step and it works. I checked the sums I could check by hand (the spread decompositions, the back of envelope in footnote 33, the regression arithmetic for 10%, 13% and 25% volatility days, the taker and provider matrix against the firm group shares). Values I give from charts are my reading of them and approximate. Later I read the QJE version all the way through as well (see "Published version, read 2026-12-01" below). I have not seen the earlier FCA Occasional Paper 50 version or run the code. I read the QJE online appendix later the same day. Later the same evening I went back over QJE Figures II to VI and Table VIII page by page against this note. Nothing changed. One thing I had not written down. In Table VIII the FTSE 250 races lose money on average at 1 ms (−0.26 bp) and turn positive by 10 ms (0.64 bp), where FTSE 100 races are already at 0.31 bp at 1 ms (QJE p. 530). After that I compared every number in the QJE tables with the working paper's tables, in order. They are the same. The only differences are section and table labels and the data availability material.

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

## Published version, read 2026-12-01
I read the QJE article (137(1):493-564) all the way through, main text, footnotes, every table and figure, the data availability statement and the reference list, and went through it against the working paper section by section and table by table. Its 72 pages hold no appendices. The journal's online appendix is a separate file, which I read afterwards (next section).

### No number in this note changes
Every number in the QJE main text and main tables is the same as in the working paper, and I checked each value this note cites against its QJE page. I have corrected no number in this note, because none needed it. The conclusions above stand as written.

### What is the same
- The text is the working paper's text with copy edits. Numbers are spelled out ("top six" for "top 6"), "and so on" replaces "etc.", GBP becomes £, and sections, tables and equations are renumbered (list below). I found no result, claim or caveat added to or dropped from the main text apart from the items under "What differs".
- Figures II to VI show the same data as Figures 4.1 to 4.5. Figure I, the exchange schematic, is redrawn in colour with a new caption.
- The headline results are unchanged. 537 and 70 races per day (Table II, QJE p. 517). Mode 5 to 10 microseconds, mean 79 and median 46 over all races (QJE p. 518), and the wrong message wins about 4% of the time (QJE p. 519). 0.043 seconds a day, 22% of FTSE 100 volume and 21% of trades (QJE p. 519, Table III on QJE p. 520). 0.48 ticks, 1.20 bp, £1.95 and £1.84 per race, median zero (Table VII, QJE p. 528). Mean profit of 0.31, 0.68, 0.83, 1.01 and 1.20 bp from 1 ms to 10 s (Table VIII, QJE p. 530). Tax of 0.419 and 0.534 bp (Table X, QJE pp. 534 to 535). R² of 0.81 (QJE p. 534, Table XV on QJE p. 553). Race price impact 30.58% of all price impact and 32.82% of the effective spread, realised spread -1.83 bp in races and +0.23 outside (full sample, QJE p. 540). -1.699 against -1.930 bp for fast and slow providers and cancel rates about five times higher for fast firms (Table XII, QJE pp. 540 to 541). Cut in liquidity cost of 16.73% (QJE p. 545, Table XIII on QJE p. 544). Scenario range 0.20 to 0.74 bp and 7.0% to 41.6%, "somewhat subjective" (QJE p. 550, Table XIV on QJE p. 549). About £60 million a year in the UK (Table XVI, QJE p. 555), $4.8 billion in global equities in 2018 with a range of $2.3 to $8.4 billion (QJE p. 556, Table XVII on QJE p. 557), and $7.0 billion in 2020 (QJE p. 557).
- The negative profit shares are in the main text too, not only in Table D.1. 20% of races are below zero at 100 ms, 22% at 1 s and 29% at 10 s, and 8% stay below zero for the whole 10 seconds (QJE pp. 550 to 551). The 86% figure for the mid moving the racers' way within 10 ms appears only in the appendix.
- The working paper's median matching engine latency of about 150 microseconds (90th percentile about 300) and the 29 microsecond reaction time with its 17 and 12 split are on QJE p. 515. The mean information horizon is "about 200 microseconds" (QJE p. 545). The 186 microsecond median I quote above is from the appendix.
- Slips that carry over to the published text. The "about 85% of the number of races" sentence is still there (QJE p. 548), and I can't check it against Table C.5 because that table is in the appendix. The introduction still gives 55% and 66% for the top three and 82% and 87% for the top six (QJE p. 499), while Section IV.B gives 54%, 63%, 82% and 85% for FTSE 100 races (QJE p. 522), and neither says the samples differ. Mean race length is 79 microseconds for all races (QJE p. 518) and 81 in the conclusion for FTSE 100 stocks (QJE p. 558). Table XVII still names SENSEX for India (QJE p. 557). In the published main text the decomposition is equation (3) (QJE p. 537). I couldn't check whether the journal's Appendix F.2 still says "(5.3)", or whether its Table E.2 still says NIFTY 50.
- Two small inconsistencies I missed on the first read, which are in both versions. The introduction says about 20% of races have negative profits "one second ex post" (QJE p. 499, p. 4), and QJE p. 532 says about 20% at 10 ms, 100 ms and 1 s, but QJE p. 550 gives 22% at 1 s. Footnote 17 sends readers to "Section 4.1 of the working paper version" for the theory (QJE p. 510, p. 12), but Section 4.1 of the BIS paper is about race frequency. The reference has to be to FCA Occasional Paper 50, which I haven't seen.

### What differs
- Table XIV (QJE p. 549), the published Table 5.1, drops the row of aggregate daily race profits in GBP for each scenario. In the working paper that row runs from £132,378 at baseline to £232,457 for 2+ within 3 ms (p. 39). The table notes still point to "Aggregate profits: Table IX" even though the row is gone. That is a small slip in the published version. Every other cell in the table is unchanged.
- The code is public now. The working paper says the code "will be disseminated" and asks anyone who wants it before publication to contact the authors (pp. 45 to 46). The QJE has a data availability statement (QJE p. 560) and footnote 44 (QJE p. 559) giving the code and a data appendix at Harvard Dataverse, [doi:10.7910/DVN/ZFDWDZ](https://doi.org/10.7910/DVN/ZFDWDZ), and on GitHub at ericbudish/HFT-Races. The LSE message data themselves cannot be shared.
- A first page footnote says the article circulated in January 2020 as an FCA Occasional Paper (QJE p. 493). The seminar thanks and the BIS disclaimer are gone.
- Two references changed. Li, Wang and Ye is now the 2021 Journal of Financial Economics paper, where the working paper had 2020 (QJE pp. 551 to 552, p. 40). The arXiv study of price differences across US exchanges is cited as Ring et al. (2019) where the working paper has Dewhurst et al. (2019) (QJE p. 496, p. 2). The Engle and Russell quote now gives its page (QJE p. 525).

### Where things moved
Working paper to QJE. Tables 2.1 and 4.1 to 4.12 become Tables I to XIII, Table 5.1 becomes XIV, and Tables 6.1 to 6.3 become XV to XVII. Figures 2.1 and 4.1 to 4.5 become Figures I to VI. Equations (4.1) to (4.7) become (1) to (7). Pages for the items this note cites:
- Data, sample and Section 165: pp. 4, 7 → QJE pp. 498, 503. Timestamps: p. 9 → QJE p. 506. Exchange schematic: p. 8 → QJE p. 504.
- Race definition: pp. 12 to 15 → QJE pp. 510 to 515. Information horizon and footnote 21: p. 15 → QJE pp. 514 to 515.
- Races per day (Table 4.1): p. 17 → QJE pp. 516 to 517. Durations (Figure 4.1): p. 18 → QJE p. 518. Volume in races (Table 4.2): p. 18 → QJE pp. 519 to 520.
- Winners and losers (Figure 4.2): QJE p. 522. Firm groups (Figure 4.3, Table 4.4): QJE pp. 523 to 525. Chance races (Table 4.5): QJE p. 527.
- Fees footnote 27: p. 24 → QJE p. 527. Profits (Tables 4.6, 4.7): QJE pp. 528 to 530. Footnote 28: QJE p. 529.
- Tax (Tables 4.8, 4.9): p. 27 → QJE pp. 532 to 535. Spread decomposition and cost cut: pp. 30 to 35 → QJE pp. 536 to 545. Half spreads: QJE p. 537.
- Sensitivity (Section 5, Table 5.1): pp. 36 to 39 → QJE pp. 545 to 550. Missed races where losers send nothing: p. 36 → QJE p. 546. "About 85%": p. 38 → QJE p. 548.
- Extrapolation (Tables 6.1 to 6.3): pp. 43 to 44 → QJE pp. 552 to 557.

### What it changes for 02
Nothing in "What it means for my work" changes. The one new thing is the public code. Their race detection and mark to market code could show how they handle partial fills and the price a resting order is filled at, which is the fill price question I raise above. I haven't opened it.


## QJE online appendix, read 2026-12-01
I read the 45 page online appendix all the way through, Appendices A to F, every table and figure, and compared every number in it with the appendices bound into the working paper. Apart from the list of other BIS working papers at the back of the BIS file and the way the significance levels are written, the numbers are the same, in the same order. So nothing this note takes from Appendices A to F changes. The 29 microseconds and its 17 and 12 split, the 186 microsecond median horizon, Table B.2, Figure B.1, Table B.13, Tables C.1 and C.5, Table D.1 and Table E.2 all read as in the working paper.

Things I noticed.
- The appendix still uses the working paper's numbering. It points to "Table 4.1", "Figure 4.1" and "Section 3.4" of the main text, where the QJE article has Table II, Figure II and Roman numbered sections. Appendix F.2 calls the decomposition equation (4.3) in its title and (5.3) further down, and the QJE article prints it as equation (1) (QJE p. 536). A reader going from the journal article to the appendix has to translate.
- Table E.2 still names NIFTY 50 for India, where the QJE Table XVII notes name SENSEX.
- The QJE text sends readers to "Online Appendix Table B.1" for more on the distribution of race durations (QJE p. 518). In the appendix B.1 is the symbol date version of the races per day table, and the duration table is B.2. The working paper has the same pointer.
## Still to do
- Look at the public code (Dataverse doi:10.7910/DVN/ZFDWDZ) for how fills are priced, before the 02 replay fill rule is fixed.

## Used in
- [02-cost-of-latency-curve](../02-cost-of-latency-curve/), literature check, and as the source for the size of the stale quote loss that the model leaves out.
