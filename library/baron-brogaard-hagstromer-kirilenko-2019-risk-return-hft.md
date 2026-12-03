# Baron, Brogaard, Hagströmer & Kirilenko (2019), Risk and Return in High-Frequency Trading

## Citation
Matthew Baron, Jonathan Brogaard, Björn Hagströmer and Andrei Kirilenko (2019). *Risk and Return in High-Frequency Trading*. Journal of Financial and Quantitative Analysis 54(3):993-1024, June 2019. [doi:10.1017/S0022109018001096](https://doi.org/10.1017/S0022109018001096). Published online 2018.

## Reading depth
I read the published article all the way through, pages 993 to 1024, including every table, figure and footnote and the reference list. Until 2026-12-03 I had read only the article, not the Supplementary Material (Sections A1 to A11), which holds the fee adjustment, the alternative latency measures, the persistence regressions and the firm list, and where the article only pointed to it I claimed nothing about its contents. I then read the Supplementary Material in full on 2026-12-03, see the section on it at the end.

## Core idea
Does being fast pay, and is it absolute speed or rank that matters? Using regulator data that names the firm on every trade, the authors measure each high frequency firm's reaction time and relate it to its trading revenue. Their answer is that rank among competitors explains revenue far better than raw speed (pp. 993 to 997).

## Data
- Swedish Transaction Reporting System from Finansinspektionen, every trade with firm identifiers across all venues and dark pools, matched to Thomson Reuters Tick History for microsecond stamps and the order book (pp. 998 to 999).
- 25 OMX S30 stocks (six cross listed names dropped), January 4, 2010 to December 30, 2014, 1,255 trading days (pp. 998, 1000).
- 16 firms that call themselves high frequency traders and trade at least 10 MSEK a day on 50 or more days. A behaviour based classification gives nearly the same list (pp. 999 to 1000, footnote 9).

## Methods
- REVENUES per firm and day, cash from sales minus purchases plus closing inventory marked to market. No fees. Also returns on maximum position, Sharpe ratio, factor alphas, volume and revenue per MSEK traded (pp. 1000 to 1001).
- DECISION_LATENCY, the 0.1% quantile of the time from a firm's passive fill to its next aggressive trade in the same stock and venue within 1 second, per firm and month (pp. 1001 to 1002). A simulation puts the chance of a spurious sub 50 microsecond reading below 0.2% across all 15,169 firm, stock, venue and month cells (footnote 15).
- Panel regressions of performance on log latency plus TOP1 and TOP5 rank dummies, month fixed effects, standard errors clustered by firm and month (p. 1006).
- A difference in differences around two colocation upgrades at NASDAQ OMX Stockholm, March 14, 2011 and September 17, 2012 (pp. 1009 to 1011).
- Price impact and realized spread at 10 seconds as channels, a probit on trading after large index futures moves, and concentration, persistence and entry tests (pp. 1012 to 1020).

## Main results
- Median firm earns SEK 6,990 a day with a Sharpe ratio of 1.61. The 90th percentile earns SEK 61,354 with a Sharpe ratio of 11.14. Decision latency runs from 42 microseconds at the 10th percentile to about 0.5 seconds at the 90th (Table 1, p. 1003).
- The fastest firm's latency falls from about 62 microseconds in 2010 to about 10 in 2014. The average across all firms stays near 25 milliseconds (Figure 1, p. 1005).
- Rank beats raw speed. Alone, log latency carries a coefficient of minus 14,020 SEK a day per standard deviation. Add the rank dummies and controls and it loses significance, while TOP5 adds SEK 15,451 and TOP1 a further SEK 24,639 over a constant of SEK 10,894 (Table 2, column 3, p. 1008). The fastest firm earns about 4.7 times a slow one by my arithmetic, which matches their "approximately five times".
- The gain is in volume, not revenue per trade (Table 2, columns 10 to 15).
- Colocation upgrades. Firms that move up the rank gain SEK 41,978 a day more than firms that move down, but the test rests on 7 firms and 6 degrees of freedom, and the authors call it suggestive (Table 3, p. 1010; p. 1011).
- Channels. Top five firms show 0.645 bps more price impact at 10 seconds over a 3.960 bps intercept, and 0.477 bps more realized spread when passive (Table 4, p. 1013). After large futures moves the fastest are more likely to trade aggressively in the direction of the move (marginal effect 0.006), and the top five are less likely to be caught passively on the wrong side (Table 5, p. 1015).
- Revenue concentration is high and flat, 0.275 to 0.354 on a Herfindahl index. New entrants are slower, earn less and exit more (Figure 2, p. 1018; Table 6, p. 1020).
- The cost of the whole industry to other traders is 0.113 to 0.426 bps, about an exchange taker fee and an order of magnitude below the 2 to 6 bps effective spread (p. 1021, Figure 3).

## Limits
- One market, 25 large stocks, 16 firms. Footnote 4 says an earlier version on E-mini futures found the same, but I haven't seen it.
- Revenue, not profit. Fees and technology costs are handled only in the supplement, which I read on 2026-12-03 (see below). It adjusts for exchange fees and compares with public filings of other firms, but never nets costs out of these 16 firms' revenues.
- The latency measure assumes the passive fill triggers the aggressive trade, which the authors say can't be confirmed (p. 1002). It can't be measured for firms that use one order type.
- Tick History stamps are taken when data reaches its servers, not at the venue, which adds noise (p. 1011).
- Small slips. Table 6 labels the exit column "×10³" while the text reads 1.455 as a 1.455% daily rise, a factor of ten apart if the label holds (p. 1020). The text says the passive NEWS coefficients in Table 5 are negative, but the TOP1 one is +0.001 (insignificant). Footnote 15 writes "15.169" for 15,169. The reference list gives Budish, Cramton and Shim (2015) as volume 30 of the QJE, which is volume 130.

## What it means for my work (my own inference)
- Not a test of Moallemi and Sağlam. It measures firms' reaction times and revenues, not the cost of delay for a resting order, and has no σ√Δt over spread variable.
- It supports the idea that latency competition is about rank, so the cost of a given delay depends on who else is in the book. Moallemi and Sağlam's trader has no competitors. That is a reason to treat any fit of their closed form on real books as a model check, not a law.
- The 10 second realized spread result says fast passive traders avoid adverse selection. Moallemi and Sağlam assume buyer arrivals independent of price, so adverse selection is the part their model leaves out. This bears directly on the planned 03 question on the cost of being right.
- The decision latency idea, the low quantile of a reaction time, is a neat way to read speed off trades alone. Crypto data has no firm identifiers, so I can't copy it, but it is worth keeping in mind.

## Used in
02 literature check (no proposal folder yet). Likely 03.

## Open questions
- Does the E-mini version in footnote 4 give anything closer to a delay cost curve? The Supplementary Material's Section A10 doesn't (read 2026-12-03, see below).
- Which reading of the Table 6 exit coefficient is right?

## Supplementary Material, read 2026-12-03
On 2026-12-03 I got the journal's Supplementary Material from Cambridge Core, one zip file, "Baron et al. supplementary material", holding a 35 page PDF titled Online Appendix and dated November 14, 2017. I read it all the way through, Sections A1 to A11, both footnotes and Tables A1 to A14. It has no figures. I checked the arithmetic I could check by hand, the rows of Table A10 (each sums to 100%), the event counts in Table A11 (11, 5 and 4 up and the same down, 40 in all) and the trend numbers in Section A11 against Table A14. Page numbers below are the appendix's own.

What it holds.
- A1, data processing (pp. 2 to 5). Time stamps are shifted by whole hours where a firm's median first and last trades are out of line with the 8 am to 4:30 pm GMT session. Regulator trades are matched to Tick History within one second, so where no trader IDs exist (outside NASDAQ OMX Stockholm), 6.5% of transactions in the busiest case have a possibly noisy sub second stamp. Primary and secondary reports of the same trade are merged in five steps.
- A2, Table A1 (pp. 5 to 6, 19). Stock by stock size, turnover, tick, quoted and effective half spreads of about 2 to 6 bps, 10 second squared return volatility and a fragmentation index of 1.76 to 2.32 across five venues.
- A3, Table A2 (pp. 6, 20). 19 of the 25 firms that are members of NASDAQ OMX Stockholm, named.
- A4, Table A3 (pp. 6 to 7, 21). Four inventory accounting methods give similar cross sections. Method 1 is the one used in the article and matches Table 1 there.
- A5, Table A4 (pp. 7 to 8, 22). Swedish Fama French and momentum factors built from Compustat Global.
- A6, Table A5 (pp. 8 to 9, 23). Public filings of Virtu, KCG, GETCO, Flow Traders and Jump. Trading profit margins run from 27.4% to 64.5%, per trade fees are about 40% to 80% of costs, and fixed costs 15% to 30%. Their argument that revenue tracks profit across firms rests on these five firms, not on the 16 in the sample.
- A7, Tables A6 and A7 (pp. 9 to 10, 24 to 25). Exchange fees in 2014. Taker fees are 0.15 to 0.5 bps and Chi-X pays makers a rebate of 0.15 to 0.225 bps. Under the highest NASDAQ OMX fees mean daily revenue falls from SEK 18,181 to 12,012, and under Chi-X's from 18,181 to 17,525.
- A8, Table A8 (pp. 10 to 11, 26). Separate dummies for the five fastest firms. Revenue falls with rank from RANK1 to RANK5 in both revenue columns, SEK 58,288, 40,358, 35,262, 23,756 and 11,588 without controls.
- A9, Tables A9 to A11 (pp. 11 to 13, 27 to 29). With firm fixed effects TOP1 keeps a revenue effect of SEK 22,673 (5%) and TOP5 drops to nothing. The monthly rank transition matrix shows the top rank held 52.5% of the time. In 40 moves into or out of the top three, firms that move up earn more in the next three months and firms that move down earn less, with the combined effect significant only at 10% for revenue.
- A10, Table A12 (pp. 13 to 15, 30 to 31). Two other latency measures. QUEUING_LATENCY counts how often a firm is first to post at a price level just emptied by a trade, with no time stamps involved. MEAN_LATENCY is the mean of the passive to aggressive gaps shorter than 1 ms. With the first, TOP1 carries the effect as in the article. With the second, TOP5 is significant and TOP1 isn't.
- A11, Tables A13 and A14 (pp. 15 to 18, 32 to 35). Persistence coefficients of 0.235 daily and 0.631 monthly for revenue. Industry revenue is flat to slightly rising (SEK 22,682 a year, 10% level) on a base of about SEK 166,000 a day. The cost of intermediation to other traders rises by about 0.056 bps a year from 0.127 bps.

Slips and inconsistencies I found.
- Table A7 can't be the Table 1 cross section with fees taken off. Fees only lower revenue, so every percentile should fall, but the 10th percentile goes from SEK −7,572 in Table 1 to −2,228 in Panel A. The text's claim that no firm's revenue changes sign can't be checked from the table.
- The text says performance is "monotonic in latency" among the top five (p. 11, and footnote 21 of the article, p. 1007). Revenue is, but RANK3 beats RANK2 for returns (0.575 against 0.396), the Sharpe ratio (12.1 against 9.01) and volume (563 against 496) in Table A8.
- Section A6 says margins range over "all four firms" while Table A5 has five.
- Section A7 says fees range from 0 to 0.325 bps, but Table A6 lists a 0.5 bps taker fee under the liquidity provider scheme. The article quotes 0.15 to 0.50 bps (p. 1021).
- Section A11 sends the trend estimates to "Table 13, Panel B", which is Table A14, Panel B, and the table caption calls the trend equation (4) where the text numbers it (A1).
- The article says revenue per MSEK traded shows no significant persistence (p. 1019). In Table A13 the standardized version doesn't, but the rank order version does (0.029 at 10% daily, 0.134 at 5% monthly).
- The article points to "Section A1" for the 2 to 6 bps effective spreads (p. 1021). They are in A2 and Table A1.

What it means for 02. Nothing in the supplement is a cost of delay for an order. Every latency variable is a firm's speed or rank, and every outcome is a firm's revenue, so my earlier question about A10 has a clear answer. It gives no delay cost curve. It doesn't cite or test Moallemi and Sağlam. The one number of use to me is the scale of fees, 0.15 to 0.5 bps for takers in 2014 Stockholm, which sits next to the cost of intermediation of 0.1 to 0.4 bps and is a useful yardstick for how small a per trade latency cost has to be to matter.

Reading depth now. Full text of the published article with every table and figure, and the full Supplementary Material, Sections A1 to A11 and Tables A1 to A14.

