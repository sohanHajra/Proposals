# Garvey & Wu (2010), Speed, Distance, and Electronic Trading

## Citation
Ryan Garvey and Fei Wu (2010). *Speed, distance, and electronic trading: New evidence on why location matters*. Journal of Financial Markets 13:367-396. [doi:10.1016/j.finmar.2010.07.001](https://doi.org/10.1016/j.finmar.2010.07.001). Available online July 22, 2010.

Read in the published version, pp. 367 to 396. Page numbers in this note are the journal's own.

## Reading depth
I read it all the way through on 2026-12-01, the text, every footnote, all seven tables, the three figures and the reference list. There is no appendix. I checked the arithmetic I could check by hand, the totals and differences in Table 5, the differences in Table 6, the order counts in Tables 1 and 2, and the percentage readings the text gives for the Table 2 coefficients. Values I give from Figures 1 to 3 are read off the bars and approximate. The robustness checks in Section 3.2.1 (time to first fill, stock by stock regressions, 50 and 250 mile radii) and the realized spread regressions are described in words only, with no tables (p. 379, footnote 28; p. 384), so I could not check them. Later the same evening I went back over Figures 1 to 3 and Tables 2 and 6 page by page against this note. Nothing changed. The Table 6 total of $1,505 is printed as described, and 782,747 less 497,393 is 285,354. On the same evening I also went through Tables 1, 3, 4, 5 and 7 cell by cell. Table 1 and every Table 5 difference and total over shares check, as do the Table 7 differences, and the order counts in Table 5 add to the Table 3 sample sizes (517.8 and 524.0 thousand). Nothing in the note changed. One thing worth adding. Matched FC traders in Table 7 also show a higher mean price change for market orders (3.0 cents) than FC traders overall in Table 5 (1.83 cents), which fits my guess below that Table 7 averages across traders, though it doesn't prove it.

## Core idea
Traders who send orders from near the New York data centers get filled faster than traders farther away, and the slower ones pay more. The paper shows this with one direct access broker's order data, where each trader's physical branch office is known, and asks whether the gap comes from distance itself or from more skilled traders choosing to sit in New York (abstract, pp. 367 to 371, Section 5).

## Data
- Proprietary order data from one large US direct access broker headquartered in the New York area, 36 branch offices in 17 states, October 7, 1999 to August 1, 2003 (p. 372). Only branch office traders, so location is known. Branch terminals are set to official US time (footnote 13, p. 372).
- Nasdaq listed stocks only, since they traded fully electronically then. Negotiated and algorithmic orders are dropped (pp. 372 to 373). Over 98% of the sample matches Reuters tick data and CRSP (p. 373).
- Table 1 (p. 373): 2,215 traders, mean distance to New York 993 miles (sd 1,065), 3,414 stocks, $65.3 billion traded, 6.6 billion shares, 5,572,124 trades, 3,651,523 orders.
- Distance is MapQuest mileage to Canal and Centre Streets in lower Manhattan (p. 375). Financial center (FC) traders are within 100 miles, 1,039 traders in 16 branches; distant (D) traders are the other 1,176 in 20 branches (p. 379).
- Market orders went to Nasdaq dealers and limit orders mostly to ECNs, mainly Island and Attain (p. 374, footnote 25 on p. 378).

## Methods
- Execution time is submission (the click) to final fill, share weighted across fills (p. 375). So it starts after the decision and includes everything from the trader's screen to the fill.
- Orders are split by price at submission against the NBBO into market orders, marketable limit, price setting (at or inside the quote) and away from the quote (p. 377).
- Execution time is modelled with a Weibull accelerated failure time model, equation (1), with cancels treated as censoring, following Lo, MacKinlay and Zhang (pp. 377 to 378). Costs use OLS, equation (2) (p. 384).
- Controls are order size, side, percentage spread, inside depth, half hour volume, half hour price range over average price as volatility, a decimal pricing dummy, time of day dummies, turnover, market cap, 1/price, 25 trader groups by order size and activity, and ECN dummies for limit orders (p. 378). Standard errors are clustered by trader and day (footnote 27, p. 379).
- Cost for marketable orders is the effective spread at submission. For limit orders it is an ex post cost against the far side of the NBBO five minutes after the fill (pp. 382 to 383).
- The "cost of latency" has two forms. Table 4 regresses the midpoint change from submission to execution. Table 5 measures the fill price against the NBO (for buys) seen at submission, which is zero if the order fills at the quote it saw (pp. 384 to 388).
- Section 5 matches each FC trader to the D trader with the smallest sum of relative gaps on five measures (total value, daily value, order size, number of orders, short selling share), equation (3) on p. 391. 890 FC traders are matched to 534 D traders (pp. 391, 394).

## Main results
- Speed. Mean market order execution is 4.90 s for FC traders and 8.68 s for D traders (Figure 1A, p. 376). By band it is 5, 7.05 and 10.18 s for under 1,000, 1,001 to 2,000 and over 2,000 miles (p. 377, Figure 1B). The authors note Goldstein et al. report 7.7 s on Nasdaq in 2003 Q2 (p. 376).
- Controlled, the FC coefficient for market orders is −0.0284 (p = 0.0125), 2.80% faster. It is −0.0567, −0.0602 and −0.1152 for the other three order types, all p ≤ 0.001. The log distance coefficient is positive in all four, p < 0.0001 (Table 2, p. 380).
- So most of the raw speed gap for market orders goes away under the controls. The decimal pricing dummy is −0.7607 for market orders (Table 2, p. 381), about 53% faster after decimals on my conversion, far bigger than the location effect.
- Order mix. About 17% of price contingent orders were marketable, 65% price setting and 18% away from the quote (Figure 2, p. 378; text p. 377).
- Effective spread for market orders is about $0.08 for FC and $0.19 for D traders, and $0.10, $0.13 and $0.25 by band (Figure 3, p. 383; text pp. 383 to 384). In OLS the FC coefficient is −0.0075, 0.75 cents, and 2.02, 0.74 and 1.43 cents for the other order types (Table 3, p. 385; text p. 384). R² is 16.08% for market orders and 0.61% for price setting orders (Table 3, p. 386). The realized spread FC coefficient is reported in the text as −0.0367 for market orders, with no table (p. 384).
- Information content. Mean midpoint move five minutes after the fill is 7.2 cents for market orders and −2.7 cents for limit orders, both significant (p. 382). The authors take this as market orders carrying information.
- Midpoint move from submission to execution (Table 4, p. 387). FC coefficient −0.0066 for market orders and −0.0042 for marketable limit orders, log distance +0.0022 in both, all p < 0.0001. R² is 3.4% to 4.3%. Depth is −0.0088, spread −0.0007 (p = 0.0335) and half hour volatility −0.0052 (p = 0.31) for market orders.
- Fill against the quote seen at submission (Table 5, p. 388). Market orders, mean 1.83 cents for FC and 4.11 cents for D, share weighted 0.45 and 1.37 cents, total $2,288,716 on 504 million shares against $3,017,089 on 220 million. Marketable limit orders, 1.61 against 4.90 cents mean, 0.71 against 1.67 share weighted. All differences p < 0.0001. Totals over shares match the share weighted figures, and the differences add up.
- Stock day version. Mean FC minus D difference is −1.8 cents for market orders and −1.6 for marketable limit orders, medians −0.23 and −0.44 cents, over 869 and 722 stocks (p. 389, footnote 30).
- Behaviour (Table 6, p. 390). FC traders cancel more (54.82% against 48.92% of value), use more market orders (43.31% against 36.59%), hold shorter (2,512 against 2,738 s) and send more orders a day (38.66 against 35.32 mean, 38 against 14 median).
- Matched traders (Table 7, pp. 392 to 393). For market orders the FC trader is faster by 1.28 s mean, with 4.4 cents lower effective spread, 2.4 cents less midpoint drift and 1.1 cents better fill against the quote, all significant. Means are 8.486 s for matched FC and 9.766 s for matched D traders.

## Limits
- The delays are seconds, from click to final fill through a broker, Nasdaq dealers and the public internet. The authors themselves compute about 16 ms of light time from Los Angeles (p. 371) and put the rest down to network switching that "can potentially add seconds" (p. 371, footnote 9). Nothing in the data shows where the seconds go, so the link from mileage to time is an association, not a measured path.
- After controls the market order speed effect is 2.8% (Table 2), small next to the raw 4.90 against 8.68 s. The cost results are bigger and steadier than the speed results.
- Selection is the obvious worry and Section 5 only matches on trading style, not on stocks, time or information. The match is loose. Matched D traders trade less in total and send fewer orders, but trade a little more per day and per order (Table 7 Panel A, p. 392).
- The "cost of latency" is not split from information. Market orders carry a 7.2 cent five minute move (p. 382), so part of the drift between submission and fill is the trader's own signal getting into the price, which the authors use as their argument (pp. 369, 382).
- No cost is scaled by the spread. Spreads, volatility and the tick changed a lot over 1999 to 2003, with decimals in 2001.
- One broker, active semi professional traders, Nasdaq only, 1999 to 2003 (pp. 372 to 373).

## Slips and inconsistencies I found
- The text says FC marketable limit, price setting and away from the quote orders fill 15.01%, 7.51% and 10.07% faster (p. 379). With the same conversion it uses for market orders (e to the coefficient minus 1), the Table 2 coefficients of −0.0567, −0.0602 and −0.1152 give about 5.5%, 5.8% and 10.9%. The market order figure, 2.80% from −0.0284, does match.
- Table 6 prints the mean trade value difference as $1,505 (p = 0.2088), but $782,747 minus $497,393 is $285,354 (p. 390). The median row does subtract correctly.
- "FC traders submit 11% more orders" (pp. 370, 389). Table 6 gives 38.66 against 35.32 mean, about 9.5%, and 38 against 14 median. Neither is 11%. The other three percentages (9% shorter holding, 12% more cancels, 18% more market orders) match the means.
- Table 5's caption and the text define the sell side price change against the national best offer at submission (p. 388). It should be the best bid, which is what Table 7's caption says (p. 392).
- The text says the midpoint change is "2.4 cents ... greater for FC traders than for matched D traders" (p. 394). Table 7 shows it smaller for FC traders, $0.021 against $0.045.
- The text says the matched trader differences are all significant and "for marketable limit orders, the results are similar" (p. 394). For marketable limit orders the median speed difference is +0.597 s with FC slower (p = 0.198), the Panel C median speed difference is +0.313 (p = 0.766), and the mean price change difference has p = 0.055 and 0.081 (Table 7, p. 393).
- Matched FC traders average 8.486 s for market orders (Table 7) while all FC traders average 4.90 s (Figure 1A). The paper doesn't say why. My guess is that Table 7 averages across traders rather than orders, but that is a guess.
- Figure 1B's under 1,000 mile bar reads nearer 5.4 s to me, where the text says 5 s (pp. 376 to 377). The other two bands match.
- Figure 2's split of 17%, 65% and 18% does not match the regression samples in Table 2, which give about 17%, 69% and 14% (524.0, 2,167.4 and 442.3 thousand orders). The four Table 2 samples add to 3,651.5 thousand, exactly Table 1's order count, so Figure 2 must count something else, and the paper doesn't say what.
- The intro says 3.6 million orders (p. 369), the text after Table 1 says 3.7 million (p. 373), against 3,651,523 in Table 1.
- Section 3.2.1 says it measures time to the first fill and in the next sentence that it measures time to the last fill (p. 379). The second is the main measure, so the paragraph reads as if a sentence was edited halfway.
- The text says FC traders fill market orders "1.8 cents lower" than the quote (p. 388), which only reads right for sells. The intro says "worse" (p. 370).
- Small things. The matching screen drops pairs with a matching error "greater or less than 1" (p. 394). A citation reads "Barclay, Barclay, Hendershott, McCormick, 2003" (p. 382). Table 2 marks market controls "No" for market orders even though the text says the spread, depth, volume and volatility controls apply to all order types (pp. 378, 381). I read "market controls" as the ECN dummies, which only limit orders need.

## How it relates to Garvey (2012)
Same first author and, as far as I can tell, the same kind of data, a US direct access broker's branch office traders on Nasdaq stocks, with distance measured to the same Manhattan corner. The 2012 paper runs to May 2006 and this one stops in August 2003, so I take the 2012 sample to be an extended version of this one, but neither paper says it is the same broker. The 2012 "latency cost" is the same quantity as this paper's Table 5 price change, and Garvey (2012) cites this paper for the location result and repeats it in its Exhibit 3A ([note](garvey-2012-latency-cost-information.md)). This paper is about where the trader sits. The 2012 paper is about whether informed traders pay less. The sizes differ (about 1 cent mean in 2012 against 1.8 and 4.1 cents here), which fits the later, mostly decimal sample, but I have not checked why.

## What it means for my work (my own inference)
- It is not a test of the Moallemi and Sağlam closed form and does not cite it. There is no σ over spread, no √Δt and no model. My "no direct test found in my search" stands.
- The delays are seconds of human and network time from 1999 to 2003. My delays run from 1 ms up. Even its FC traders wait thousands of times longer than my shortest delay, so no number here transfers.
- Its cost of latency on market orders rests partly on the orders being informed. The 7.2 cent five minute move (p. 382) means some of the drift between click and fill is other traders reacting to the same news. 02's trader decides at random, so that drift should be absent there. So the real traders' cost here is a mix of information and delay, and 02 measures only the delay part, on purpose. It fits what I wrote for Garvey (2012), that 02 measures what latency would cost a modelled trader, not what it cost anyone in fact.
- Table 4 is the closest thing in the paper to 02's shortfall at a delay, a midpoint move over the time to fill. Its controls point the same way as Garvey (2012). More depth, less drift. The volatility coefficient is negative and not significant (−0.0052, p = 0.31), where the model would want more volatility to mean more cost, but the volatility proxy is a half hour high low range and the cost is in cents, not spreads, so I read it as no evidence either way.
- A tempting back of envelope. D traders wait 1.77 times as long as FC traders (8.68 against 4.90 s) and pay 2.25 times as much against the quote (4.11 against 1.83 cents). A square root of time would give about 1.33 and linear 1.77. The two groups differ in stocks, size, style and information, so I don't treat this as saying anything about how cost scales with delay, and I won't cite it that way.
- No change to the 02 plan.

## Used in
02 literature check (no preregistration yet), as the location study that Garvey (2012) builds on.

## Open questions
- Is the broker the same one as in Garvey (2012)? Neither paper says.
- What does Figure 2 count, given that it doesn't match Table 2's samples?
- Why are matched FC traders so much slower (8.486 s) than FC traders overall (4.90 s)?
