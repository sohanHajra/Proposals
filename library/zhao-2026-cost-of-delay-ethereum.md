# Zhao (2026), The Cost of Delay: Evidence from the Ethereum Transaction Fees Market

## Citation
Yinhong Zhao (2026). *The Cost of Delay: Evidence from the Ethereum Transaction Fees Market*. Working paper, Department of Economics, Princeton University, version dated June 2026. An earlier version is on SSRN as "The Cost of Delay: Evidence from the Ethereum Transaction Fee Market" (2023), [doi:10.2139/ssrn.4436697](https://doi.org/10.2139/ssrn.4436697).

My copy is the June 2026 revision, 87 pages, main text pp. 1 to 45 and a supplemental appendix pp. 46 to 87. Page numbers here are the paper's own, which match the page count of my copy. My lit search on 2026-11-28 only had the 2023 abstract. As far as I know this version isn't published.

## Reading depth
I read the whole paper on 2026-12-02. That's the text, all 29 footnotes, the references, Figures 1 and 2 and Tables 1 to 5, and the full supplemental appendix. That means the proofs in A.1 (Lemmas 1 and 2, Theorem A.1, Corollary A.1.1, Remarks 1 to 3), the mixture identification argument in A.2 and the estimation steps in A.3, the cubic delay cost version in Appendix B, the EIP-1559 version in Appendix C, and Figures D.1 to D.10 and Tables D.1 to D.8.

What I checked. Every percentage reduction in Table 5 against its loss levels, and the distributional claims in Section 5.2 against the delay percentiles (all reproduce to rounding). The headline value of time against the 30 second cost, the daily loss against mean cost times daily count, the EIP-1559 reduction, the overlap arithmetic for the two MEV screens, the lag sums in Table D.1, the difference column and t in Table D.2, and the sample sizes across Tables 1 to 5 and D.2 to D.8. I worked through the derivative behind equation (17) and the P₁ formula in Appendix B by hand (both right). I followed the existence proof and the identification argument step by step without trying to find gaps in them. Script `zhao_check.py` in my working folder.

What I read off charts, approximately. Figure 2, Figures D.3 to D.10. Values I give from those are rough.

What I couldn't check. Everything that needs the data. The delay costs come from a nonparametric slope fitted in short windows on mempool data from Liu et al. (2022) that isn't public, so I can't rerun any estimate, and no code is linked in the paper. I also didn't check the ETH price, the Etherscan bot labels or the gas schedule against outside sources beyond what I say below from memory.

## Core idea
Ethereum in July 2021 sold block space by a repeated first price auction. You post a gas price bid, higher bids get into blocks sooner, and everyone can see roughly how long a given bid will wait. If delay costs a user c dollars per second, the user should bid until one more gwei saves exactly as much expected waiting as it costs. So the slope of expected delay against the bid, which you can estimate from the data, turns each observed bid into that user's c (equation 2, p. 14; equation 4, p. 17). The paper does this for about 10 million transactions and then uses the costs to price alternative block designs (pp. 2 to 6).

## Data
- Blocks 12,895,000 to 12,954,999, July 25 to August 3, 2021, 11,811,229 transactions (p. 10). Mempool arrival times from four nodes run by Liu et al. (2022). Delay is the time from first sighting in the mempool to the timestamp of the next block after inclusion. Two outages are noted (p. 11, footnote 13). About 3% of transactions are sent privately and have no delay.
- Table 1 (p. 41): median gas price 34 gwei, median delay 18 s with a mean of 699 s, median of 1 block waited, median transaction value $48 and mean $21,795.
- The post reform check in Appendix C uses blocks 13,050,000 to 13,109,999, late August 2021 (p. 67).

## Model and method
- Queue model taken from Huberman, Leshno and Moallemi (2021). Blocks arrive as a Poisson process, capacity is fixed, higher bids go first, and delay cost is linear, so utility is R − c·W(b) − b·q (pp. 13 to 16).
- Two kinds of user. Delay types care about how long they wait. MEV types care about where they sit inside a block (arbitrage, liquidations, mints), so their bids say nothing about delay. MEV types get a delay cost of zero.
- MEV is screened two ways (pp. 18 to 21, Appendix A.2 and A.3). Directly, by gas prices more than 3 standard deviations from the block mean, by anything ahead of those in the first 20 slots, and by Etherscan's MEV bot labels, which flags 3.4%. And by a two group mixture on each address's response of its bid to block time and to 30 second ETH volatility, which flags 4.2%. The union, 6.4%, is dropped.
- Estimation (p. 17). Average block time and load every 15 minutes, the bid distribution and density every minute with an Epanechnikov kernel, and the slope of blocks waited against load by local polynomial. Per transaction standard errors are about three quarters of the estimate (p. 18; 76% in Table 5).
- Counterfactuals (pp. 26 to 30). Loss is the sum of c times delay. For changes to supply the paper proves the bid ranking doesn't change (Lemma 2, p. 51), so it replays the observed order through the new block schedule without solving a new equilibrium. The set of transactions is held fixed (footnote 25).

## Main results
- The median user values 30 seconds of delay at $0.38, about $45 an hour (pp. 4, 22). The median realized cost is $0.30, 7.1 bps of transaction value. The distribution is very skewed. The mean 30 second cost is about $10.5 against a $0.38 median (Tables D.4 and D.5), so the mean value of time is about $1,260 an hour.
- Daily loss from delay is $9.88 million before EIP-1559 and $7.38 million after, a 25.3% fall (p. 26, Table D.7). In the simulation, whose baseline is $8.80 million (Table 5, p. 45), ordering by true delay cost would cut the loss 32.0%, FIFO would make it 11 times larger, a 30 million gas cap would cut it 32.9%, twice as many half size blocks 13.6%, and both together 63.9% (pp. 28 to 30).
- Costs are higher for swaps, CEX transfers and bridge calls than for plain transfers (Table 4, p. 44). Accounts with 101 to 10,000 transactions have the steepest average cost curves (Figure D.6).
- The cubic version gives a nearly linear curve at the median and a daily loss of $16.2 million (Appendix B, Table D.5). The EIP-1559 version gives a median of $49 an hour against $45 (Appendix C).
- Footnote 21 (p. 22) matters most for me. The part of the delay cost that moves with short run ETH volatility is about 1% of the marginal cost even for swaps, about 3% of the realized loss, and under 2% in the most volatile windows. The author puts this down to a calm month.

## Limits
- One nine day window in July 2021, a calm market by the author's own account (footnote 21). The post reform check is one more window.
- c is a revealed preference number that only means what the model says it means. It rests on linear cost, users knowing the delay curve, and the MEV screen being right. The labelling rule for the mixture (the component that responds more is MEV) is a convention, not something the data pins down (p. 56).
- Individual estimates are noisy (relative SE about 76%). The aggregate intervals in Table 5 treat each window's fit as independent and are very tight (relative SE 0.5% to 1.9%).
- The supply counterfactuals hold the set of transactions fixed and ignore propagation and security, which the author says (pp. 27, 31).
- Several caps and trims only show up in the appendix. Realized cost is capped at $600 (Tables D.5 to D.8, Appendix B), delay at one hour and blocks waited at 25 (Figure D.4), and c is trimmed "to the same range as Section 3" (p. 66). Section 3, Section 5 and Table 5 state none of them.

## Slips and inconsistencies I found
- The top decile of the 30 second cost is $18 on p. 4 and $18.0 on p. 23. Table D.5 gives $16.04 and Table D.4 gives $16.017, and $16.04 times 120 is the $1,922 an hour in Table D.6. So $18 is the odd one out.
- The full sample baseline in Table D.6, Panel A, gives a daily loss of $9.49 million. Tables D.5 and D.7 and the text give $9.88 million on what reads as the same definition (capped mean times 1.25 million a day).
- The introduction says the status quo "performs slightly worse than a counterfactual first best" (p. 5). Section 5.2.1 puts the gap at 32.0% (p. 28).
- Table 4 has no volatility regressor, but the text says it shows higher costs for transactions sent when the market is more volatile (p. 24). The text also says the estimates are "consistent across measures". Transaction value is significant only for the 30 second measure (0.220) and has the wrong sign and no significance for realized cost (−0.0100, SE 0.0243). Bridges are significant only in column 1.
- Table D.2 splits addresses into 10,670,010 delay type and 281,931 MEV type transactions, 2.6% MEV, which matches neither 3.4%, 4.2% nor 6.4%. The text on p. 21 describes that table as showing that transactions flagged by direct measurement respond like the mixture's MEV group, which is not what the caption says it splits on.
- I couldn't get the screen shares back from the sample sizes in Table D.4. Against the 10,955,408 transactions with a valid gas price, dropping the direct flags removes 3.0%, the mixture flags 4.6%, the union 6.1%, an overlap of 1.5%. The text says 3.4%, 4.2%, 6.4% and 1.3%. The base may be different, but it isn't stated. Separately, 3.4 + 4.2 − 1.3 is 6.3, not 6.4, which could be rounding.
- The robustness check that drops swaps and NFTs keeps "about 86% of the sample" (p. 30). Table D.8 keeps 9,153,237 of 10,284,954, which is 89%. The text and caption say what remains is ETH and token transfers and CEX and bridge interactions, but by Figure 1 those are about 65% of transactions, so the rest must be other contract calls.
- Figure 1 has CEX interactions at 7.9%, and so does footnote 14. The text on p. 11 says 7.8%. Footnote 14 adds 39.2, 14.2, 7.9 and 3.3 to "at least 64.1%". They add to 64.6, and since the categories can overlap the union could be smaller, so "at least" doesn't follow either way.
- About 1.25 million transactions a day (footnote 24, Table D.5). 11,811,229 transactions over July 25 to August 3 is about 1.31 million a day.
- Table 1 gives transactions per minute a mean of 10,248, eight times its 90th percentile of 1,234. At about 1.3 million a day the average minute has about 900. Something odd sits in that row.
- Appendix B says pooling "inflat[es] the average" and that the two versions "agree in the center" (pp. 59, 62). In Table D.5 the cubic's mean 30 second cost is lower (1.74 against 10.53) and its median three times higher (1.14 against 0.38). Only the daily loss is higher. Figure D.8 then puts the cubic at about $0.37 for 30 seconds at the median coefficients, a third of that table's $1.14 median.
- Appendix C says the 1/[m log m] decay of Ω "keeps the cost of even the most aggressive over-bidders bounded" (p. 66). Since c = q/Ω, the cost grows like m log m without bound. It grows slowly, but it isn't bounded.
- Figures D.9 and D.10 are described as showing the same distribution before and after EIP-1559 "within each category". Medians agree for transfers and swaps. By my reading of D.10 the CEX median falls from about 161 to 116, bridges rise from about 20 to 27 and other contracts from 55 to 68. In D.9 the lowest bin holds roughly twice the share before as after.
- Table 3's entry gap elasticity of 0.70 is described as passing through "nearly one for one" (p. 12).
- Smaller things. Figure D.2 shows the post reform MetaMask screen (max fee and priority fee), not what users saw in July 2021. Figure D.1 is the Shanghai version of the gas schedule, and as I remember it some of its entries came after July 2021. Figure 2 converts at $2,500 per ETH as "approximately the average price of ETH in July 2021", which from memory is high; it was nearer $2,000 for most of that month. Table D.3's caption says time fixed effects and the table says block. "Fernstenberg" for Ferstenberg in the reference to Engle et al. (2012), from memory. Section 5.2.2 calls Ethereum's block time 12 seconds, which is the proof of stake figure; the sample is under proof of work at about 13.

## What it means for my work (my own inference)
- It cites Moallemi and Sağlam (2013) twice, once as "one exception" that tries to quantify the cost of latency in high frequency trading (footnote 1, p. 2) and once as the price risk channel (p. 3). It doesn't test the closed form. There's no √Δt and no price path. The delay cost is assumed linear in time and inferred from what people pay to skip the queue. My "no direct test found in my search" stands.
- The scale is a different world. Delays of seconds to minutes in a block queue, against my milliseconds in an order book. The two "costs of delay" share a name, not an object.
- Footnote 21 is the interesting bit for 02. When the paper tries to isolate the part of the delay cost that moves with short run volatility, which is the σ√Δt channel Moallemi and Sağlam price, it finds about 1% of the marginal cost. That is revealed preference over seconds in a calm month, so it doesn't predict anything about my replay. It's still a warning against assuming price risk dominates the cost of being late. In a replay, a lot of what I'll measure may be queue and fill effects, not the price moving.
- The cubic check in Appendix B is a template I can borrow in spirit. Fit a flexible shape alongside the one I preregister and report both, so the √Δt shape is tested against something rather than assumed.
- The counterfactual replay holds the order fixed and the participants fixed, which is the same limit my replay has. Other traders don't change what they do when I'm slower.
- No change to the 02 plan.

## Used in
02 literature check (no preregistration yet), as the crypto paper on the cost of delay. It measures settlement delay on chain, not order book latency.

## Open questions
- Which baseline is right, $9.49 million or $9.88 million, and whether the $600 cap and the one hour delay cap apply to the main estimates.
- What base the MEV shares (3.4%, 4.2%, 6.4%) are computed on.
- Whether a replication package or the mempool data will be released with a published version.
