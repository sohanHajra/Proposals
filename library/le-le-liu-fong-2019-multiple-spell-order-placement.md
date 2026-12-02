# Le, Le, Liu & Fong (2019), Dynamic Limit Order Placement Strategies, Survival Analysis with a Multiple Spell Duration Model

## Citation
Anh Tu Le, Thai-Ha Le, Wai-Man Liu and Kingsley Y. Fong. *Dynamic limit order placement strategies: survival analysis with a multiple-spell duration model*. Annals of Operations Research 297 (2021), pp. 241 to 275, special issue on networks and risk management. Published online September 22, 2019. [doi:10.1007/s10479-019-03384-y](https://doi.org/10.1007/s10479-019-03384-y).

Read in the published version, 35 pages. Page numbers in this note are the journal's (241 to 275). This is the companion the 2020 IRFA paper points to as the first use of the method ([note](le-le-liu-fong-2020-multiple-duration-order-placement.md)).

## Reading depth
I read the whole paper on 2026-12-01, main text, footnotes, Table 1 (summary of times between events), Table 2 (explanatory variables), the nine results tables (Tables 3 to 11, pp. 252 to 273), Figures 1 to 3 and the reference list. Figures 1 and 2 are 3D bar charts of the Table 1 means and I read their shape, not values, off them. For every coefficient in Tables 3 to 11, a little over 1,800 cells, I divided it by its standard error to see whether the stars fit. I checked every N row against Table 1 and checked that large plus small equals pooled in each period. I looked at the printed Table 8 page itself for the odd N row. I checked each claim in Section 4 and the conclusion against the table it points to.

## Core idea
Follow every limit order through its whole life on the ASX, submission, partial execution, revision, full execution or cancel, and model the time to each next event with a multiple spell duration model borrowed from labour economics. Ask what drives each transition and whether the drivers differ by where the spell started. Compare three years that sit either side of two exchange upgrades.

## Data
- SIRCA AusEquities order data for 40 ASX200 stocks, 20 large (top 20) and 20 small (ranked 111 to 130), in August of 2000, 2007 and 2011 (p. 243). August is picked for earnings season. 2000 is the SEATS era, 2007 the first year of ITS, 2011 the first year of ASX Trade.
- 12,791,710 order events and 6,246,955 unique limit orders, 2,226,475 (35.64%) with more than one event after submission (pp. 243, 247). The share checks.
- Durations are in minutes (Table 1 note, p. 245). Timestamp precision is not given.
- "Each sample consists of 20 large and 20 small stocks, ranked by market capitalisation" (p. 243). Whether the same firms are in all three years is not said.

## Methods
- Twelve transitions, from submission, partial execution or revision to full execution, partial execution, revision or cancellation (pp. 248 to 249).
- Proportional hazard with an exponential baseline and a random individual effect for unobserved heterogeneity (equation 2, p. 249). The exponential is justified by "preliminary analysis (unreported)" (p. 248).
- Covariates follow Lo, MacKinlay and Zhang (2002), PRICEGAP (distance from the midquote), INITRADE (sign of the last trade), same side and opposite side liquidity, MKDPR (an interaction of depth and last price), ORDSIZE, plus PREVDUR (time in the previous spell) (pp. 249 to 251). All are fixed at the start of each spell.

## Main results
- Times between events fall sharply across the upgrades. Submission to first revision for buys goes from 18.5 minutes in 2000 to 1.6 in 2011, and submission to cancel from 37.9 to 2.0 (Table 1, pp. 244 to 245, text p. 251).
- In 2000, PRICEGAP is mostly negative, so orders priced near the midquote move on sooner (Table 3, p. 252). INITRADE is negative for every buy column and positive for every sell column. Same side depth slows every transition except some from partial execution. Opposite side depth speeds revisions and cancels from partial execution (pp. 252 to 254).
- PREVDUR is negative for spells after a revision or a partial execution. An order that sat longer moves on more slowly (p. 254, p. 262).
- In 2007 and 2011 PRICEGAP turns positive for buys, read as fast monitoring of defensively priced orders (pp. 259, 262).
- The conclusion is that what drives a transition depends on where the spell started and that the difference grows as latency falls (p. 269).

## How the results read against the tables (my own reading)
- The stated exponential fit is hard to square with Table 1. An exponential duration has a standard deviation equal to its mean. In Table 1 the standard deviation is 1.7 to 5.1 times the mean across the 2000 rows (47.7 against 21.2 for buy submission to full execution), 3.5 to 7.0 times in 2007 and 5.0 to 14 times in 2011 (12.0 against 2.0 for submission to cancel), leaving out the one row with a mean of 0.0. Covariates can explain some spread, but a gap this wide points to a hazard that is not flat in time, which is the assumption every estimate rests on.
- The maximum durations sit just under 360 minutes in every row, the length of the ASX trading day. That suggests spells were cut at the close. The paper doesn't say how orders still open at the close were handled.
- "Most of the PRICEGAP estimates are positive and significant in both samples of the ITS and ASX Trade periods" (p. 259) holds for buys. For 2011 sells (Table 9, Panel B, p. 267) nine of twelve PRICEGAP coefficients are negative and significant and two are positive. For 2007 sells (Table 6, Panel B) six are negative and significant and three positive.
- "They are significantly negative across limit order events that are originated from both revisions and partial executions" (p. 262), said of PREVDUR after the upgrades. In 2011 partial execution to revision is positive and significant in all four pooled and large stock panels (0.007, 0.007, 0.011 and 0.008, Tables 9 and 10) and insignificant for small stocks (Table 11).

## Slips and inconsistencies I found
- ASX Trade "improved the exchange's latency from 30 to 300 ms" (p. 262). That would be ten times slower. The 2020 IRFA paper has 300 µs.
- The conclusion dates the ITS to 2016 (p. 269). It was October 2006 (p. 243).
- Table 3, Panel A gives N = 105,661 for revision to partial execution (p. 252). Table 1 has 10,561, and the large and small tables add to 10,561 (9,058 plus 1,503).
- Table 8, Panel A prints four N values as 2,401,218,331, 71,244,169, 1,707,915,782 and 2,184,219,101 (p. 265). The page itself shows them that way. Their first five digits match pooled minus large (24,012, 7,124, 17,079 and 21,842), so the trailing digits look like stray text.
- Table 1, Panel C prints the sell submission to cancel count as "128,3983" (p. 244). Table 9 has 1,283,983.
- One star does not fit its standard error. Table 8, Panel B, MKDPR submission to cancellation is −0.357*** with 0.176, a ratio near 2.0, which is a 5% result (p. 265). Every other cell I checked fits.
- Section 4.2 says the 2007 size split sell results are "mostly consistent with the pooled sample (Table 9)" (p. 269). The 2007 pooled table is Table 6.
- Table 2 gives 162,795 buy and 158,210 sell observations (p. 251) and does not say which year. Neither matches the submission counts in Table 1 for any year (94,307, 887,765 and 2,010,691 for buys).
- The submission spells in Table 1 add to 6,247,315, which is 360 more than the 6,246,955 unique orders (p. 247). Small, but every order should have at most one submission spell.
- Table 1 has 0.0 minutes mean for 2011 buy submission to full execution on 30,943 spells, next to 2.3 minutes on 162,180 spells for sells (p. 244). The buy and sell sides are otherwise close, and the paper doesn't comment.
- The Unobhet row is called a random individual effect (p. 249) and is negative and significant in many cells, for example −0.113 and −0.134 in Table 3, Panel A (p. 252). As in the 2020 paper, what number the row reports is not said.
- References, as far as I can tell. Ahn, Bae and Chan (2001) is listed as Journal of Finance volume 61; it is in volume 56. Van Ours (2004) is listed in "Journal of Accounting and Finance"; I believe it is the Journal of Comparative Economics 32, 37 to 55. I have not opened either.

## What it means for my work (my own inference)
- It does not test the Moallemi and Sağlam closed form and does not cite it. There is no trader level delay, cost or fill price. "No direct test found in my search" stands.
- It does answer one open question from the 2020 note. Durations are in minutes, and the authors take a revision without a more aggressive price to lose time priority (p. 254), though they don't cite an ASX rule for it.
- The strongest thing for 02 is Table 1's spread. Real repricing times are far from memoryless and far from a fixed clock. That fits what I took from the 2020 paper, that real traders reprice on events. 02 still measures what delay costs the Moallemi and Sağlam trader on real books, and the write up should keep saying so.
- No change to the 02 plan.

## Open questions
- Were the same 40 firms used in 2000, 2007 and 2011?
- How were orders still open at the close treated, censored, dropped or carried to the next day?
- Which sample is in Table 2?
- What fit was used to choose the exponential, and was a Weibull or a piecewise baseline tried?

## Used in
02 literature check (no preregistration yet).
