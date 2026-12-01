# Manahov (2026), Speed, Order Cancellation, and Market Quality in Electronic Financial Markets

## Citation
Viktor Manahov (2026). *Speed, order cancellation, and market quality in electronic financial markets*. Journal of Asset Management 27, article 29, 17 pages. [doi:10.1057/s41260-026-00462-2](https://doi.org/10.1057/s41260-026-00462-2). Revised 8 March 2026, accepted 14 May 2026, published online 29 June 2026 (p. 1). RePEc lists it as volume 27, issue 3, pages 1 to 17, September 2026 ([IDEAS](https://ideas.repec.org/a/pal/assmgt/v27y2026i3d10.1057_s41260-026-00462-2.html)). I read the published version. Page numbers below are its own, 1 to 17.

An earlier version of the same study is on SSRN as paper 4580566, listed under the title "Superhuman Speed in Futures Markets Trading: Is There a Case for Stricter Regulation?" (2023). I have not read that version.

The same author also has "The implications of extraordinary speed in contemporary financial markets trading" in the Journal of Risk, volume 27, issue 6 (2025), [doi:10.21314/JOR.2025.011](https://doi.org/10.21314/jor.2025.011), RePEc handle rsk/journ4/7962286, online at Risk.net from October 2, 2025 ([Risk.net](https://www.risk.net/node/7962286), [IDEAS](https://ideas.repec.org/a/rsk/journ4/7962286.html), [York Research Database](https://pure.york.ac.uk/portal/en/publications/the-implications-of-extraordinary-speed-in-contemporary-financial/)). Its abstract makes the same claims in nearly the same order. HFTs cancel within 20 milliseconds, trade ahead of others, create arbitrage between the E-mini S&P 500 and SPY and profit after costs, slower traders face higher execution costs, and batch auctions are proposed. From the abstracts it looks like the same study in a second journal under a new title. I only saw the listings and the abstract, not the full text, so I can't say how much of the text overlaps. The Journal of Asset Management paper does not cite the Journal of Risk article; the only Manahov papers in its reference list are from 2016 and 2020 (p. 16).

## Reading depth
I read the whole PDF on 2026-12-01, all 17 pages, main text, footnotes 1 to 11, equations 1 to 22, the reference list and the author note. I went through the equations against the text but didn't rederive anything. The main text has no tables and no charts. Every result is reported as "Online Appendix Table 1" to "Table 14", and the robustness stocks are in Online Appendix B. I have not read the online appendix, so every number below is as the text states it and I could not check any of them against the tables behind them. I checked by hand the few sums the text lets me check (the 83% share on p. 7, the transformed coefficients on p. 11, the share of August profit at 0 to 20 ms).

## Core idea
Using 2021 data for the E-mini S&P 500 future (ES) and the SPDR S&P 500 ETF (SPY), the paper says high frequency traders cancel many orders within about 20 milliseconds, then trade ahead of other traders and run statistical arbitrage between ES and SPY. It says this earns profits after costs that persist from day to day, that slower traders face higher execution costs, and that batch auctions every 20 milliseconds would help (abstract, p. 1; pp. 4, 13).

## Data
- ES from CME, millisecond data bought from Nanex, January 1 to December 31, 2021. Only four front months are analysed, February, May, August and November 2021, to stay away from expiry. Regular hours only, 8:30 a.m. to 3:15 p.m. Central (p. 5).
- SPY from the SIP over the same year, trades on nine exchanges, no dark pools (pp. 2, 5, 7).
- Bank of America, Ford and Cisco as a robustness check, in Online Appendix B (p. 5).
- HFTs are found through a broker identifier, 103 firms (p. 2, footnote 3). The paper says the data let it track each order by its ID and rebuild the book with queue positions (p. 2). It does not say where the broker identifiers come from.
- Costs assumed for profits: $4.0 a contract for ES and $0.005 to $0.01 a share for SPY on p. 5, but $0.11 a share for SPY on p. 8. See the slips below.

## Methods
- Cancellation timing. A life table estimate of the probability that an order is cancelled within t ms of submission (equation 5, p. 6).
- Anticipatory trading. Following Brogaard (2011), counts of trade sequences such as HN against NH, where H is an HFT trade and N a non HFT trade, extended up to nine trades (equation 6, p. 6).
- Arbitrage. An opportunity is any time one market's bid beats the other's ask by at least $0.010 for at least 4 ms, taken as the one way light time from Chicago to New York. Anything shorter is dropped as not tradeable (equations 7 and 8, p. 7).
- Profits. Daily profit from signed trades with leftover inventory marked at the day's mean price, again after Brogaard (2011) (equation 10, p. 8). Sharpe ratios annualised with √252 and tested with Bailey and López de Prado's probabilistic Sharpe ratio (equations 11 and 12, p. 8). Persistence from a regression of today's log profit on yesterday's, plus volume and volatility (equation 13, p. 8). Profit split by horizon with a Fourier decomposition of inventory and price changes (equations 14 to 17, p. 9).
- Market quality. Where cancelled orders sat relative to the quotes, with a z test of two proportions (p. 10). A regression of log time to cancel on an HFT dummy, order cancellation and controls, citing Lo, MacKinlay and Zhang (2002) (equation 18, p. 11). Effective spread on the same right hand side (equation 21, p. 12). Order to trade ratios (equation 22, p. 12).
- The t statistics are adjusted with Connolly's (1989) correction for very large samples (equation 4, p. 6).

## Main results (as stated in the text)
- HFT orders: P(cancel within 20 ms) = 0.092 and P(cancel within 1,200 ms) = 0.996. For retail investors 0.002 and 0.588. HFT execution probability 0.180, "especially in the first 300 milliseconds" (p. 6, Online Appendix Table 1).
- Anticipatory trading is positive and significant for buys and sells in all four months (p. 6, Online Appendix Table 2).
- Simultaneous cancellations peak at 21,563 in August 2021. Arbitrage opportunities number 18,014 in August (83% of simultaneous cancellations), 15,906 in May (80%), 13,378 in February (78%) and 10,495 in November (75%) (p. 7, Online Appendix Table 3). 18,014 over 21,563 is 83.5%, so the August share checks. The other months' cancellation counts aren't in the text.
- HFT profit in ES is $514,369 in August 2021, $480,993 in May, $411,367 in February and $325,265 in November, more than in SPY (p. 8, Online Appendix Table 5). These are monthly totals (p. 9).
- Sharpe ratios for ES of 3.18 (August), 2.96 (May), 2.53 (February) and 2.10 (November), all significant at 5% (p. 8, Online Appendix Table 6).
- Yesterday's profit predicts today's, mostly at 1%, and the coefficient shrinks once volume and volatility go in (p. 9, Online Appendix Table 7).
- In August, $322,659 of profit comes at horizons of 0 to 20 ms and $5,013 at 1,101 to 1,200 ms (p. 9, Online Appendix Table 8). The first is about 63% of the August total of $514,369.
- For ES orders that live up to 20 ms, HFTs account for 78.14% of cancels inside the quotes and 10.02% at the best quotes. For SPY 71.22% and 13.67%. Above 20 ms, ES falls to 59.82% and 13.99%, SPY to 52.28% inside (p. 10, Online Appendix Tables 9 and 10). The z test says the short lived share is higher at 5% (p. 10, Online Appendix Table 11).
- HFT dummy in the cancel time regression is −0.7014 for ES and printed "−0.63.65" for SPY (p. 11, Online Appendix Table 12). In the effective spread regression it is −0.0699 for ES, read as an effective spread 6.9 cents lower for HFTs (p. 12, Online Appendix Table 13).
- Order to trade ratios above 1 for ES in February, May and August, and for SPY in May and August (p. 12, Online Appendix Table 14).

## How it cites Moallemi and Sağlam (2013)
Once, in footnote 8 on p. 5, and in the reference list on p. 16 ("The cost of latency in high-frequency trading", Operations Research 61(5): 1070 to 1086). The footnote marker sits on the sentence giving transaction costs of $3.54 a contract for ES and about $0.08 a share for SPY. The footnote reads in full:

> Unlike most equity markets, the E-Mini S&P 500 futures market does not involve maker-taker transaction costs. Moallemi and Sağlam (2013) compare human time frame trading of 500 milliseconds with high-frequency trading of 1 millisecond and conclude that the difference in the payoff is almost the same as trading costs faced by institutional investors.

That is the only mention. The paper does not use their model, their closed form or any of their numbers, and nothing in it is a test of them. The footnote is close to what Moallemi and Sağlam say on p. 1083, that going from 500 ms to under 1 ms is worth about $0.0015 to $0.0025 a share, about the same size as institutional commissions and fees (see my note on that paper). "Almost the same" is a little stronger than what they say, and their comparison is to under 1 ms rather than to 1 ms.

## Slips and inconsistencies I found
- The SPY cost is $0.005 to $0.01 a share on p. 5 and $0.11 a share on p. 8, for the same profit calculation. The sentence before that on p. 5 starts "According the transaction costs amount to $3.54 ... and approximately $0.08 per share" with the source missing, and the footnote placed there is about something else.
- The introduction puts the $514,369 peak in "August 2010" (p. 3). Everywhere else it is August 2021 (p. 8), and the data are from 2021.
- The cancel time coefficients don't convert as stated. The text gives −0.7014 as "70.1 per cent (e^−0.7014 − 1) faster" and the SPY one as about 64% (p. 11). e^−0.7014 − 1 is about −0.504, so about 50% shorter. For −0.6365, the closest reading of the misprinted "−0.63.65", it is about −0.471. The 70.1% just restates the coefficient.
- On the same regression the text reads a negative spread coefficient as "as the bid-ask spread narrows, limit order cancellations intensify" (p. 11). With log time to cancel on the left, a negative spread coefficient means wider spreads go with faster cancels. The depth coefficient, also negative, is read as more depth going with faster cancels, which does fit a negative sign. So the same sign is read two opposite ways in one paragraph. Without Table 12 I can't tell which reading the numbers support.
- The effective spread result on p. 12 first says the negative HFT dummy indicates "that higher order cancellations increase execution costs" and then concludes HFTs "will likely incur lower execution costs as order cancellations increase". The −0.0699 coefficient becomes "6.9 cents" with no unit given for the effective spread. The same paragraph says Table 13 shows HFTs "negatively affect price discovery" with no price discovery measure defined anywhere.
- P(cancel within 1,200 ms) of 0.996 and an execution probability of 0.180 for HFT orders (p. 6) add to more than one if they are for the same orders over the same window. The text doesn't say how the 0.180 is defined.
- The abstract calls the 20 ms cancels "a substantial share" and the conclusion "a large number" (pp. 1, 15). The one probability given is 0.092 (p. 6).
- The 20 ms batch auction proposal is said to rest on "the distribution of cancelled orders reported in Online Appendix Table 2" (p. 13). On p. 6 that distribution is Table 1, and Table 2 is the anticipatory trading test.
- The arbitrage rule compares ES and SPY bid and ask quotes directly with a $0.010 tolerance (equation 8, p. 7). ES is quoted in index points at $50 a point and SPY trades near a tenth of the index, and no scaling or hedge ratio is given. The SPY data are also described as transactions (pp. 2, 5). Footnote 2 says the SIP carries best quotes as well, but the text never says SPY quotes were used, and the rule needs them.
- The p. 7 conclusion that "only a relatively small proportion of simultaneously cancelled orders are resubmitted" is drawn from the share of cancels that line up with arbitrage opportunities, which says nothing about resubmission.
- Equation 6 has eight rows running from two trades (HN) to nine, but the text says three to nine period sequences (p. 6). Equation 9 multiplies β, χ and ε rather than adding the error (p. 7). Equation 15 uses w and equation 16 uses ω for the same frequency (p. 9).
- The order to trade ratio's denominator, "Volume Limit", is only defined as "a volume element" (p. 12). Calling a ratio above 1 the point where market quality gets worse isn't explained.
- On p. 5 the regular hours run to 3:15 p.m. Central and are described as the time when the underlying stocks are open, but cash equities close at 3:00 p.m. Central.
- The introduction calls the ES data direct feed data from CME (p. 2), while p. 5 says they were bought from Nanex.
- The limitations section says the 2024 tick size change took increments from $0.01 to "as little as $0.001" (p. 14). As far as I know that rule set a half cent tick for some stocks, but I didn't check the rule text for this note.
- References. Aquilina, Budish and O'Neill is listed with "C. O'Neill" (p. 16); the third author is Peter O'Neill. Samuelson (1965), Folger (2015), Saliba (2020), Hendershott and Riordan (2011), Guesnerie and Rochet (1993) and STP (2022) are cited in the text but are not in the list. Names are misspelt in the text ("Brogard", "Korajczk", "Makveld"). Footnote 10 has a sentence with no subject ("suggest that a deeper and larger trading network ...", p. 12).
- A point of my own, not a slip I can prove. For ES, which nearly always has a one tick spread, 78.14% of short lived HFT cancels being "inside quoted contract prices" (p. 10) is hard to picture, since an order inside a one tick spread can't exist. I'd need Table 9's definitions to know what was counted.

## What it means for my work (my own inference)
- It is not a test of the Moallemi and Sağlam closed form. It cites them once, in a footnote about transaction costs (above), and has no latency cost curve, no σ over spread and no delay variable for a trader. My "no direct test found in my search" stands.
- The closest it comes to speed and fill quality is the HFT dummy in the effective spread regression (p. 12). That is a level gap between trader groups, not a cost as a function of delay, and its units are unclear, so I can't use it as a benchmark.
- The 4 ms floor on arbitrage (p. 7) is a design choice, not a measurement, and it sits above my shortest delay of 1 ms. I'm not taking anything from it.
- The cancel time numbers (0.092 within 20 ms for HFTs, 0.002 for retail, p. 6) are the one thing that touches 02, as a rough sense of how long resting orders live in ES. Given the slips above and the missing appendix I wouldn't lean on them.
- No change to the 02 plan.

## Still to do
- Read the online appendix if I can get it, starting with Tables 1, 9, 12 and 13.
- Read the Journal of Risk version next to this one, to see how much of the text and the numbers are the same.

## Used in
02 literature check (no preregistration yet).
