# Le, Le, Liu & Fong (2020), Multiple Duration Analyses of Dynamic Limit Order Placement Strategies and Aggressiveness in a Low-Latency Market Environment

## Citation
Anh Tu Le, Thai-Ha Le, Wai-Man Liu and Kingsley Y. Fong (2020). *Multiple duration analyses of dynamic limit order placement strategies and aggressiveness in a low-latency market environment*. International Review of Financial Analysis 72:101575. [doi:10.1016/j.irfa.2020.101575](https://doi.org/10.1016/j.irfa.2020.101575). Received January 30, 2020, revised July 10, 2020, accepted August 31, 2020, online September 22, 2020 (p. 1).

Read in the published version, 16 pages. Page numbers in this note are its own. I also had the journal's pre proof of the accepted manuscript (54 pages) and used it only to check the tables and numbers against the published text.

## Reading depth
I read the published paper all the way through on 2026-12-01, main text, footnotes, all twelve results tables, Table A1 in the appendix and the reference list. There are no figures. For every coefficient in Tables 1 to 12 I divided it by its standard error to see whether the stars fit, and I checked each claim in Section 5 and in the conclusion against the table it points to. I added up Table A1 and its cumulative columns. I have not read the companion paper, Le, Le, Liu and Fong (2019) in Annals of Operations Research, which the authors say first used the same method (footnote 4, p. 2), and I have not gone back to Hasbrouck and Saar (2009), whose two hypotheses this paper tests.

## Core idea
Traders on a fast exchange do not just submit and wait. They cancel and revise. The paper follows each displayed limit order through its life on the ASX and models the time to each cancel or revision with a multiple spell duration model, so that the time an order spent in an earlier spell can feed into the next one (pp. 1 to 2, 4). It uses this to test the two readings of fleeting orders in Hasbrouck and Saar (2009). The "cost of immediacy" reading says a trader cancels to take a cheaper market order. The "chasing" reading says a trader cancels or revises to follow a price that moved away (p. 5). Latency is the backdrop, two samples taken just after two ASX platform upgrades, and not a variable in the model.

## Data
- ASX order and trade records from SIRCA, with date, time, stock, price, volume and event type (submission, revision, execution, cancellation) for each order (p. 4).
- Two months, August 2007 and August 2011, chosen because they follow the move from SEATS to ITS in October 2006 and the launch of ASX Trade in November 2010, and because August is reporting season (p. 3). Exact trading days are not listed.
- Per period, 20 large stocks (the top 20 common stocks in the ASX200) and 20 small ones (ranked 111th to 130th) (p. 3). The paper does not say whether the same 40 names were used in both years.
- Displayed limit orders only. Undisclosed orders are left out (footnote 10, p. 3).
- Exchange latency is given as 85 ms under SEATS, 30 ms under ITS and 300 microseconds under ASX Trade, with capacity going from 20,000 to 100,000 orders a second, all from a Nasdaq OMX press release of December 3, 2010 (p. 1, footnote 2). The authors do not measure latency themselves.
- Table A1 (pp. 14 to 16) counts events per order over 152,291 buy orders and 152,854 sell orders. For buys, 3.67% have length 1, 61.77% length 2, 18.12% length 3, and the cumulative share reaches 94.83% at length 5 and 96.74% at length 6. Sells are close, 4.40%, 61.94%, 17.47%, then 94.96% and 96.86%. The longest buy order has 59 events and the longest sell order 100. By my count from the table the mean length is about 2.73 for buys and 2.70 for sells. The table does not say which period or periods it covers.
- No other descriptive statistics. There are no counts of cancels or revisions, no duration summaries, no sample size under any of the twelve tables and no statement of timestamp precision or of the time unit for durations.

## Methods
- Four transitions are modelled, submission to cancellation, submission to revision, revision to cancellation and revision to revision (p. 4). Revisions are then split. An aggressive buy revision raises the price with volume the same or higher, a defensive one lowers the price with volume the same or lower, and the reverse for sells (p. 4). How the aggressive and defensive columns are estimated next to the plain "Revision" column is not explained.
- The hazard for spell c of series i, from state k to state j, is a baseline hazard times exp(β′X) times a random individual effect v (equation 1, p. 4), following Gagliarducci (2005). The form of the baseline hazard, the distribution of v and the estimation method are not stated.
- Covariates (pp. 5 to 6).
  - Price aggressiveness, the limit price relative to the best same side quote at submission, as in Hasbrouck and Saar (equations 2 and 3).
  - Δq Same and Δq Opposing, the relative change in the best same side and opposite side quote since the spell began, signed so that a positive Δq Same means the market moved away from the order and a positive Δq Opposing means the other side got more expensive (equations 4 to 7). The time t they are measured at is not pinned down.
  - Order size, the log of volume times price (equation 8).
  - Fleeting orders, the log of the larger of one and the number of orders cancelled within two seconds in the previous 5 minutes.
  - Volatility, the highest minus the lowest midquote over the previous 5 minutes (equation 9). Spreads, the time weighted quoted spread over the previous 5 minutes (equation 10). Market depth, the time weighted shares on both sides of the book over the previous 5 minutes (equation 11). None of these three is scaled by price.
  - Lagged duration, for spells that start at a revision, and "Unobhet" for unobserved heterogeneity.
- Twelve tables, buy and sell for the pooled 40 stocks, the large 20 and the small 20, in each of the two periods (Tables 1 to 12, pp. 6 to 13).

## Main results
- ITS buy orders, pooled (Table 1, p. 6). A more aggressive price at submission raises the cancel hazard (0.130) and lowers the revision hazard (−0.029). After a revision it raises both (0.150 and 0.020). The authors read the first pair as cost of immediacy and the second as chasing (p. 6).
- ITS sell orders, pooled (Table 2, p. 7). Aggressiveness at submission does nothing to cancels (0.001) and has a large positive effect on revisions (4.550, standard error 1.270). The authors put the weaker sell side result down to a "bullish run" in the period and give no evidence for it (p. 6). Δq Same is positive in six of eight columns, which they take as chasing (p. 7).
- Δq Opposing is positive in most ITS columns, so in 2007 there is no sign that a cheaper opposite quote makes traders cancel for a market order. The authors say this plainly (p. 7).
- Market state. Cancels and revisions are more likely with more fleeting orders around, higher 5 minute volatility and wider spreads, and mostly less likely with more depth (pp. 7, 10). Larger orders are more likely to be cancelled from submission and more likely to be revised once they have been revised, which the authors tie to the monitoring story in Liu (2009) (p. 7).
- Lagged duration is negative for most revision origin spells. An order that sat longer is slower to move again, except defensive revisions, where the sign is positive (Tables 1 and 2, pp. 7 to 8). In the ITS small stock samples every revision destination has a positive sign and only cancellation is negative (Tables 5 and 6, p. 8).
- ASX Trade, 2011 (Tables 7 and 8, p. 11). The sign of aggressiveness on submission to revision flips relative to 2007, to 0.027 for buys and −0.004 for sells (p. 8). For buys a cheaper opposite quote now raises the cancel hazard (Δq Opposing −0.019), which the authors count as cost of immediacy (p. 9). For sells a same side move away lowers the cancel hazard (Δq Same −0.735) but raises the revision hazard (0.308), which they still read as chasing, by revising in place instead of cancelling (pp. 9 to 10).
- Large against small in 2011 (Tables 9 to 12, pp. 12 to 13). Aggressiveness matters less for small stocks and is mostly insignificant from submission. Large stock sell orders show chasing in both cancels (Δq Same 0.159) and revisions (0.480 and 2.502 for aggressive revisions). Small stocks show no clear chasing.
- The abstract and conclusion say the paper supports both hypotheses (pp. 1, 14).

## How the results read against the tables (my own reading)
- The buy side never shows chasing in cancels. Δq Same on submission to cancellation for buy orders is −0.191, −0.222, −0.052, −0.115, −0.130 and −0.087 in Tables 1, 3, 5, 7, 9 and 11 (pp. 6, 9, 10, 11, 12, 13), all significant. By the paper's own sign convention (equation 4, p. 5) a buy order is cancelled more slowly when the bid runs away from it. The text discusses the sell side and does not mention the buy side sign. On the sell side the same coefficient is positive in Tables 2, 4 and 10, insignificant in Tables 6 and 12 and negative in Table 8. So the chasing support for cancels comes from sell orders in some samples only.
- The conclusion's "higher aggressiveness, more cancels and fewer revisions" (p. 14) holds for ITS buys (Table 1). For ITS sells the cancel effect is 0.001 and insignificant and the revision effect is positive (Table 2). In 2011 the revision effect is positive for buys (Table 7) and the sell cancel effect is 0.002 and insignificant (Table 8).
- The cost of immediacy story is told as "spread is shortened, traders cancel for a market order" (pp. 6, 14). The Spreads coefficients mostly say the reverse, that wider spreads go with more cancels. The paper presents the wider spread result as traders reacting to poor market quality and does not set the two side by side.

## Version differences
I compared every coefficient, star and standard error in Tables 1 to 12, and every row of Table A1, against the pre proof and found the same numbers, the same stars and the same number of negative signs in each table. I did not check that each number sits in the same cell in both. Reading the text of the two side by side, I found only layout, hyphenation and reference formatting changes. The pre proof also carries a highlights list and an author contribution statement, which the published version drops. Its "please cite" line on the cover gives the journal year as 2018. Every slip listed below is in both versions.

## Slips and inconsistencies I found
- Two stars do not fit their standard errors. In Table 2 the sell, submission to defensive revision aggressiveness coefficient is 2.341*** with a standard error of 1.846, a ratio of about 1.3 (p. 7). In Table 4 the same cell is 1.559*** with 0.976, about 1.6 (p. 9). Neither reaches even the 10% level on a normal test. A few other cells sit on a boundary where the rounded numbers can't settle it, for example −0.008* (0.005) in Table 4 and −0.003* (0.002) in Table 12.
- Section 5.2 says the Spreads and Volatility coefficients in Tables 1 and 2 are "all positive and statistically significant" (p. 7). In Table 1 the four Spreads coefficients for revision origin spells (0.010, 0.004, 0.002, −0.012) are all insignificant. In Table 2 three of them are, and so are Spreads and Volatility for submission to defensive revision (0.020 and 0.014). Volatility for revision to defensive revision is negative and significant in both, −0.191 and −0.221 (pp. 6 to 7), and also in Tables 3, 4 and 5 (−0.149, −0.199, −0.055).
- Section 5.3 says aggressiveness has an insignificant effect on revisions, aggressive and defensive included, for small stock buys and sells in 2007 (p. 8). In Table 5 the submission origin revision columns are −0.026*, −0.075*** and 0.148*** (p. 10). The statement only fits the revision origin columns and Table 6.
- The same section says Spreads for small stocks from submission is "generally negative and statistically significant" (p. 8). Three of the eight cells are, −0.034 in Table 5 and −0.049 and −0.067 in Table 6. One is positive at the 10% level (0.068 in Table 5) and the other four are insignificant (p. 10).
- "Unobhet" is described as a random individual effect in equation 1 (p. 4) and as "positive and statistically significant" (p. 8), which holds in Tables 1 and 2. It is negative and significant in several 2011 cells, −1.006 (Table 7), −0.229 (Table 8), −0.777 (Table 9), −0.858 (Table 10), −1.155 (Table 11) and −1.024 (Table 12) (pp. 11 to 13). If it is a variance or a loading on a multiplicative frailty, a negative value needs an explanation, and none is given. The paper doesn't say what number the row reports.
- The text says "close to 97%" of buy orders have up to 5 events after submission (p. 4). Table A1 gives 94.83% at length 5 and 96.74% at length 6 (p. 14). The two agree only if the length counts the submission as an event, which the table does not say.
- Section 5.5 says the 2011 size split results "can be explained in a similar way as in Section 4" (p. 11). Section 4 is the method. The results it means are in Section 5.4.
- Moallemi and Sağlam (2013) are described as finding an optimal sell order "when there are random arrivals of buy limit orders" (p. 3). In that paper the arrivals are impatient buyers who take the offer, not limit orders.
- Small text slips. Footnote 2 reads "taken form" (p. 1), and footnote 10's sentence on undisclosed orders is missing a word ("less likely to be cancelled they have lower option values", p. 3).

## What it means for my work (my own inference)
- It does not test the Moallemi and Sağlam closed form. It cites the paper once in its literature review (p. 3, footnote 6) and describes it loosely. There is no trader level delay, no σ√Δt over the spread, no cost, no fill price and no execution quality anywhere in it. My "no direct test found in my search" stands.
- Latency here is the exchange's matching time in two separate months four years apart. Any 2007 against 2011 difference mixes the platform change with everything else that changed in between, and the paper does not try to separate them. I can't take a latency effect from it, let alone a cost curve.
- What it does show is how real traders on one exchange repriced. Most orders had no revision at all. In Table A1 about 62% of orders have length 2, which I read as a submission plus one ending event. When traders did act, the hazard rose with recent volatility, recent fleeting orders and wider spreads. That is a trader who reprices on events and on the state of the book, not on a fixed clock. The trader in Moallemi and Sağlam reprices every Δt by construction, and 02's replay follows their rule. So 02 measures what delay costs their trader on real books, not what it costs the traders in a sample like this one. I already frame 02 that way, so this changes nothing in the plan, but it is a fair point to keep in mind when writing up.
- Their 5 minute midquote range and time weighted spread are unscaled price levels over a horizon far longer than any delay in 02. Even a ratio built from them would not be the r of the closed form.
- No change to the 02 plan.

## Open questions
- What is the Unobhet row, a variance, a loading or something else, and how can it be negative?
- How were the aggressive and defensive revision columns estimated next to the plain revision column, as separate competing risks or as separate models?
- Which period does Table A1 cover, and were the same 40 stocks used in 2007 and 2011?
- What time unit are durations in, and what was the timestamp precision in the SIRCA data for each year?
- Did a price amendment on ITS or ASX Trade keep or lose time priority? The paper does not say, and it bears on whether a revision is really different from a cancel and resubmit.
- The companion 2019 paper in Annals of Operations Research may answer some of these. Not read yet.

## Used in
02 literature check (no preregistration yet).
