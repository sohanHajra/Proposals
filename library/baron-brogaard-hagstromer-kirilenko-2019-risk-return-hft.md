# Baron, Brogaard, Hagströmer & Kirilenko (2019), Risk and Return in High-Frequency Trading

## Citation
Matthew Baron, Jonathan Brogaard, Björn Hagströmer and Andrei Kirilenko (2019). *Risk and Return in High-Frequency Trading*. Journal of Financial and Quantitative Analysis 54(3):993-1024, June 2019. [doi:10.1017/S0022109018001096](https://doi.org/10.1017/S0022109018001096). Published online 2018.

## Reading depth
I read the published article all the way through, pages 993 to 1024, including every footnote and the reference list. I viewed Tables 2 to 6 and Figure 1 as page images because the text layer drops minus signs. I did not read the Supplementary Material (Sections A1 to A11), which holds the fee adjustment, the alternative latency measures, the persistence regressions and the firm list. Where the article only points to it, I say so and claim nothing about its contents.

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
- Revenue, not profit. Fees and technology costs are handled only in the unread supplement.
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
- Does the Supplementary Material's Section A10 (alternative latency measures) or the E-mini version give anything closer to a delay cost curve?
- Which reading of the Table 6 exit coefficient is right?
