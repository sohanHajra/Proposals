# Lehalle & Mounjid (2017), Limit Order Strategic Placement with Adverse Selection Risk and the Role of Latency

## Citation
Charles-Albert Lehalle and Othmane Mounjid (2017). *Limit order strategic placement with adverse selection risk and the role of latency*. Market Microstructure and Liquidity 3(1), 1750009. [doi:10.1142/S2382626617500095](https://doi.org/10.1142/S2382626617500095). I read the arXiv version 4 of March 15, 2018 (arXiv 1610.00261v4), 27 pages. Page numbers below are from it.

## Reading depth
I read it all the way through on 2026-11-30, main text, Appendices A to C and the member lists, and I read every chart and table (Figures 1 to 12, Tables 1 to 5). Before this I had only skimmed it. Values I quote from the charts are read off them and approximate. I did not check the transition probabilities in Appendix A line by line, only that they follow the five event setup of p. 12. I have not seen the journal version, so I can't say whether the slips below were fixed there.

## Core idea
The paper has three parts (abstract, p. 1). First, labelled trades on Nasdaq OMX show that different kinds of members accept limit order fills at different order book imbalances. Second, a Markov chain model of the first bid and ask queues lets a trader holding one small buy order choose, at each step, to stay in the queue or cancel and wait, and values the fill against the expected future price given the imbalance (the microprice), so adverse selection enters the payoff. Third, a slower trader who can only act every τ steps loses part of the value of that control, and the loss is called the cost of latency.

## Data (Section 2)
- AstraZeneca on Nasdaq OMX, January 2 to September 30, 2013, CFM's direct feed recordings matched to labelled trades (buyer ID, seller ID, size, price, timestamp), 376,672 trades (Figure 1, p. 5). Primary market share 72.24% of traded value in that period (Table 1, p. 3).
- Members are grouped into high frequency participants, global banks and institutional brokers by member code (Tables 3 to 5, p. 26). Members are brokers or firms, not end investors (p. 3).
- Table 2 (p. 6) gives the average imbalance at limit order fills. Global banks 0.35 on sells and −0.38 on buys (62,111 and 63,566 fills), high frequency participants 0.32 and −0.33 (52,315 and 46,875), institutional brokers 0.57 and −0.52 (6,226 and 4,646).

## What the charts show
- Figure 1a (p. 5): the average price move over the next 50 trades rises close to linearly with imbalance, from about −7 at −0.8 to about +6.5 at +0.8. The axis gives no unit.
- Figure 1b (p. 5): a U shape, about 0.40 near zero imbalance and 0.65 to 0.70 at the extremes, labelled "Pct of events".
- Figure 2 (p. 7): the side neutral imbalance at a limit order fill is about −0.58 for institutional brokers, −0.37 for global banks and −0.32 for high frequency participants. Split further, about −0.35 for high frequency market makers and −0.28 for high frequency proprietary traders.
- Figure 3 (p. 8): signed mid price around a limit order fill in units of the average spread, from −100 to +400 trades. Every group sits around −0.05 spreads within a few trades of the fill. For institutional brokers the price was about +0.03 a hundred trades before and falls to about −0.09 by 400 trades. For high frequency participants it was about −0.10 a hundred trades before, so the price rose into their buys. High frequency proprietary traders end highest, around −0.04.
- Figures 4 to 6 (pp. 10 to 11) are diagrams of the queue flows and of up and down price moves.
- Figure 7 (p. 15): value of the order against initial imbalance (from about −0.7 to +0.7) with and without control. Without control it climbs from about −1.2 to about +1.5. With control the order is cancelled first at imbalances below about −0.45, and at −0.7 its value is about −0.1 under constant intensities and about +0.55 under imbalance dependent ones, against −1.2 without control. Units are the model's price units, where one tick is 1.
- Figure 8 (p. 16): the gain from control is zero from about −0.4 upward and reaches about 1.0 (constant) and 1.7 (imbalance dependent) at −0.7. At the negative end the mid price at the fill is about 0.5 to 0.7 lower with control under constant intensities, and only about 0.1 lower under imbalance dependent ones.
- Figure 9 (p. 17): with control the order lives up to about 19 steps (constant) or 17.5 (imbalance dependent) at negative imbalance, against about 4 to 5 without. Elsewhere the two durations sit on top of each other. Figure 9c shows the share of paths that never cancel falling to about 0.47 at −0.7, and also to about 0.60 at +0.5 to +0.7, which the text does not discuss.
- Figure 10 (p. 18): value rises with remaining time from 2 to 9 steps, about 0.34 to 0.51 with constant intensities and 0.30 to 0.46 with imbalance dependent ones, flattening out. The share of cancels is about 0.30 with two steps left and zero with eight or nine.
- Figure 11 (p. 19), the latency part: latency cost against τ from 2 to 5, for α of 2, 5 and 10. With constant intensities it rises steadily, roughly 0.26 to 0.40 at α = 2, 0.43 to 0.64 at α = 5 and 0.69 to 1.03 at α = 10. With imbalance dependent intensities it is lower, about 0.19 to 0.29 at α = 2, but not monotone at α = 10, where it dips from about 0.49 at τ = 2 to about 0.46 at τ = 3 before rising to about 0.75 at τ = 5.
- Figure 12 (p. 27) is a diagram for Appendix C.

## The model, in short
- Large tick stock, one tick spread. Queues move by one unit per event. Cancels and trades are not told apart. Intensities depend only on the two first queue sizes. One small order with no effect on the book (Framework 1, p. 13).
- The payoff compares the fill price with a microprice P + (α/2)·imbalance, where α is a free parameter for how strongly imbalance predicts the future price (p. 13). Unfilled orders cross the spread at the horizon.
- Latency is modelled as a trader who can only change the control every τ steps of the chain (equation 5, p. 18). It is a slower decision clock, not a delay between deciding and arriving.
- All parameters are set by hand (λ+ = 0.06, λ− = 0.5, α = 4, f = 20 steps and so on, p. 15). Nothing in the model part is fitted to the AstraZeneca data. The authors say so in the conclusion and list fitting α, β, the inserted and discovered sizes and the intensities as future work (p. 20).

## Slips I found
- Figure 11b's α = 10 curve is not monotone, while the text says the cost rises with τ and cites only Figure 11a (p. 19). Both panels carry the same inner title "a) Latency cost VS Latency".
- Figure 3's caption names a market maker, a regional investment bank and an institutional broker, but the legend shows global banks, institutional brokers and HFT (p. 8). The text says the profile runs from −5 to +5 minutes, but the axis is in trades from −100 to 400.
- The text says Figure 1b is imbalance just before a change in the book (p. 5), the caption says just before a trade, and the axis is a percentage that does not read as a distribution.
- The neutralized average in Figure 2 is described for January to August 2013 in the text (p. 6) and January to September in the caption (p. 7).
- In the definition of R(a) the denominator reads Q opposite plus Q opposite (p. 6).
- The parameter list for Figure 7b gives θ disc twice, as 3 and 0.5 (p. 15). One of them must be θ ins.
- Section 4.1.1 says Appendix C explains the downward slopes on the left of Figure 7 (p. 16). Appendix C is about the right side, at high positive imbalance (p. 27).
- Section 4.1.3 says the controlled order always lives longer (p. 17). In Figure 9 the two durations are equal over most of the range.
- Leftover drafting marks. Two citations print as "[?]" (pp. 1 and 3) and a cross reference prints as "**" (pp. 16 and 17).
- The abstract says the paper is the first to connect empirical evidence, a control model with adverse selection and the cost of latency. The latency cost is only computed in the uncalibrated model, so the link to data is qualitative.

## What it means for my work (my own inference)
- It does not test the Moallemi and Sağlam closed form, and it does not cite their 2013 paper. It cites Moallemi's 2014 Paris talk on queue value (p. 2) and calls that framework linear (p. 13).
- Its cost of latency is a different quantity. It is lost control value for a trader who reacts every τ book events, in a model with no Brownian price and a free α. M&S's cost comes from a price set before the order lands. Neither one maps onto the other, so I can't use Figure 11 as a benchmark for 02.
- The point I take is about conditioning. In this model the value of acting fast depends on the imbalance at the time, and the AstraZeneca fills show members care about it. M&S's Brownian bid has no such state. If 02 ever splits its cost curve by imbalance, that would be a new question, so it would have to be written down before any data is looked at, or go to BACKLOG.md. I'm not adding it to 02's registered plan.
- No change to the 02 plan.

## Used in
02 literature check (no preregistration yet).

## Version check, 2026-12-03
arXiv still has v4 of March 15, 2018 as the latest version, the one I read. The journal version, Market Microstructure and Liquidity 3(1):1750009, doi:10.1142/S2382626617500095, is not open access on World Scientific (no access without a subscription or purchase). So I still can't say whether the slips below were fixed there. Reading depth unchanged.
