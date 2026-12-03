# Lehalle & Mounjid (2017), Limit Order Strategic Placement with Adverse Selection Risk and the Role of Latency

## Citation
Charles-Albert Lehalle and Othmane Mounjid (2017). *Limit order strategic placement with adverse selection risk and the role of latency*. Market Microstructure and Liquidity 3(1), 1750009, 34 pages. [doi:10.1142/S2382626617500095](https://doi.org/10.1142/S2382626617500095). Accepted 2017-08-01, published 2017-09-21.

Version read. The published article, read in full on 2026-12-03. Before that I had read only the arXiv version 4 of March 15, 2018 (arXiv 1610.00261v4, 27 pages), on 2026-11-30. Page numbers in this note are the journal's (1750009-1 to 1750009-34, written here as pp. 1 to 34) unless I mark them as v4. The arXiv v4 came out about six months after the journal version, so where the two differ, v4 is the later text. What changed is in its own section near the end.

## Reading depth
I read the published article all the way through on 2026-12-03, the main text, Appendices A to C, the member lists, the footnotes and the reference list, and every chart and table (Figures 1 to 11, Fig. C.1, Tables 1 and 2 and B.1 to B.3). This time I checked the transition probabilities in Appendix A line by line against the five event setup of p. 16 and the queue rules of pp. 14 to 15. What I found is under its own heading below. I compared the journal with v4 section by section, every number, every parameter list and every caption, and set Figures 3, 8 and 11 of the two side by side. I didn't compare them word by word, so small copy edits beyond the ones I list may exist. I didn't redo their numerical solution. Values I quote from the charts are read off them and approximate.

## Core idea
The paper has three parts (abstract, p. 1). First, labelled trades on Nasdaq OMX show that different kinds of members accept limit order fills at different order book imbalances. Second, a Markov chain model of the first bid and ask queues lets a trader holding one small buy order choose, at each step, to stay in the queue or cancel and wait, and values the fill against the expected future price given the imbalance (the microprice), so adverse selection enters the payoff. Third, a slower trader who can only act every τ steps loses part of the value of that control, and the loss is called the cost of latency.

## Data (Section 2)
- AstraZeneca on Nasdaq OMX, January 2 to September 30, 2013, CFM's direct feed recordings matched to labelled trades (buyer ID, seller ID, size, price, timestamp; footnote 4, p. 8), 376,672 trades (Fig. 1 caption, p. 6). Primary market share 72.24% of traded value in that period (Table 1, p. 5), given as 72% in the text (p. 4).
- Members are grouped into high frequency participants, global banks and institutional brokers by member code (Tables B.1 to B.3, p. 31). Members are brokers or firms, not end investors (p. 4).
- Table 2 (p. 8) gives the average imbalance at limit order fills. Global banks 0.35 on sells and −0.38 on buys (62,111 and 63,566 fills), high frequency participants 0.32 and −0.33 (52,315 and 46,875), institutional brokers 0.57 and −0.52 (6,226 and 4,646).

## What the charts show
- Fig. 1(a) (p. 6): the average price move over the next 50 trades rises close to linearly with imbalance, from about −7 at −0.8 to about +6.5 at +0.8. The axis gives no unit.
- Fig. 1(b) (p. 6): a U shape, about 0.40 near zero imbalance and 0.65 to 0.70 at the extremes, labelled "Pct of events".
- Fig. 2 (p. 9): the side neutral imbalance at a limit order fill is about −0.58 for institutional brokers, −0.37 for global banks and −0.32 for high frequency participants. Split further, about −0.35 for high frequency market makers and −0.28 for high frequency proprietary traders.
- Fig. 3 (p. 11): signed mid price around a limit order fill in units of the average spread, from −100 to +400 trades. Every group sits around −0.05 spreads within a few trades of the fill. For institutional brokers the price was about +0.03 a hundred trades before and falls to about −0.09 by 400 trades. For high frequency participants it was about −0.10 a hundred trades before, so the price rose into their buys. High frequency proprietary traders end highest, around −0.04.
- Figs. 4 to 6 (pp. 13 to 15) are diagrams of the queue flows and of up and down price moves.
- Fig. 7 (p. 20): value of the order against initial imbalance (from about −0.7 to +0.7) with and without control. Without control it climbs from about −1.2 to about +1.5 under constant intensities and dips a little at the right end. With control the order is cancelled first at imbalances below about −0.45, and at −0.7 its value is about −0.1 to −0.15 under constant intensities and about +0.55 under imbalance dependent ones, against about −1.2 without control. Units are the model's price units, where one tick is 1.
- Fig. 8 (p. 21): the gain from control is zero from about −0.4 upward and reaches about 1.0 (constant) and 1.7 (imbalance dependent) at −0.7. At the negative end the mid price at the fill is about 0.5 to 0.7 lower with control under constant intensities, and only about 0.1 lower under imbalance dependent ones. At +0.7 the mid at the fill is also about 0.09 lower with control under constant intensities, while the gain there stays near zero. The text only says the right side is close to 0.
- Fig. 9 (p. 22): with control the order lives up to about 19 steps (constant) or 17.5 (imbalance dependent) at negative imbalance, against about 4 to 5 without. Elsewhere the two durations sit on top of each other. Fig. 9(c) shows the share of paths that never cancel falling to about 0.47 at −0.7, and also to about 0.60 at +0.5 to +0.7, which the text does not discuss.
- Fig. 10 (p. 24): value rises with remaining time from 2 to 9 steps, about 0.34 to 0.51 with constant intensities and 0.30 to 0.46 with imbalance dependent ones, flattening out. The share of cancels is about 0.30 with two steps left and zero with eight or nine.
- Fig. 11 (p. 25), the latency part: latency cost against τ from 2 to 5, for α of 2, 5 and 10. With constant intensities it rises steadily, roughly 0.26 to 0.40 at α = 2, 0.43 to 0.64 at α = 5 and 0.69 to 1.03 at α = 10. With imbalance dependent intensities it is lower, about 0.19 to 0.29 at α = 2. At α = 5 it is flat at about 0.30 from τ = 2 to τ = 3 before rising to about 0.46, and at α = 10 it dips from about 0.49 at τ = 2 to about 0.46 at τ = 3 before rising to about 0.75 at τ = 5. Initial state Q After = 2, Q Before = 1, Q Opp = 1, so imbalance 0.5 (p. 24).
- Fig. C.1 (p. 32) is a diagram for Appendix C.

## The model, in short
- Large tick stock, one tick spread. Queues move by one unit per event. Cancels and trades are not told apart. Intensities depend only on the two first queue sizes. One small order with no effect on the book (Framework 1, pp. 16 to 17).
- The payoff compares the fill price with a microprice P + (α/2)·imbalance, where α is a free parameter for how strongly imbalance predicts the future price (p. 17). Unfilled orders cross the spread at the horizon (pp. 15 to 16).
- Latency is modelled as a trader who can only change the control every τ steps of the chain (equation (5), p. 24). It is a slower decision clock, not a delay between deciding and arriving.
- All parameters are set by hand (λ+ = 0.06, λ− = 0.5, α = 4, f = 20 steps and so on, pp. 19 to 20). Nothing in the model part is fitted to the AstraZeneca data. The authors say so in the conclusion and list fitting α, θ, the inserted and discovered sizes and the intensities as future work (p. 27). The time step Δt is never given a value (p. 16 introduces it, the numerical section doesn't set it).

## Appendix A, checked line by line
The five events of p. 16 are one unit added or removed at the bid, one unit added or removed at the ask, or nothing. Each transition in Appendix A (pp. 27 to 30) gives its event probability λΔt times (1 − λΔt) for the other three flows, which is what the five event setup implies if the four flows are independent within a step. Every event line carries the right intensity in front and the right three in the product, and the no event line has all four. The queue updates follow the rules of pp. 14 to 15. Adding to the ask, removing from the ask, adding to the bid, and the ask running out (price up a tick, new bid queue Q Ins with the order at the back, new ask Q Disc) all match. Under control s the order is out of the book and the state puts the whole bid queue in front of it (Q Before + Q After, 0), so a later c means rejoining at the back. That matches the text's "reinsert at the top of Q same" (p. 15).

What doesn't match, in both versions:
- When the bid queue runs out (case 3, p. 30) the next state keeps the price at p, under both c and s. Section 3 says the price falls by one tick in that case (p. 15, point (3)), and the ask side case moves it to p + 1 (p. 29). By the text it should be p − 1.
- Section 3 says the order is filled when Q Before reaches 0 (p. 15, point (2), and the definition of T Exec on p. 15). The appendix lets Q Before go from 1 to 0 with no fill and fills the order on the next sell at the bid (cases 1 and 2, p. 29). The Q After line of equation (2) (p. 14) fits the appendix. I can't tell which one the code used. With Q Before = 1 at the start of Fig. 11, the two differ by one event.
- The execution price on p. 17 takes the half tick branch when P(k+1) differs from P(k). After a fill the appendix freezes the price (p. 28), and the bid run out case doesn't move it, so I don't see how that branch is ever reached as written.
- The remark on p. 30 writes the total probability as about 1 plus the four λΔt terms. Adding the four event lines and the no event line, I get 1 minus terms of order Δt², so the first order terms cancel and the conclusion (about 1) holds without the extra condition. The sum also runs over states U n as well as U n+1, and the joint law of the new queue sizes is written μ n+1 in the first line and φ n+1 in the second, while μ is also the control.
- The state is written (Q Before, Q After, Q Opp, P, Exec) on p. 17 and (p, q bef, q aft, q opp, e) in the appendix. Only the order differs.
- My own arithmetic, not in the paper. With Δt = 1 and the constant intensities of Fig. 7(a), the five probabilities add to 0.6909, so either Δt is well below 1 or the probabilities are normalised in the code. The paper doesn't say which.

## Published version against arXiv v4
v4 is dated 2018-03-15, after the journal's 2017-09-21, so the direction is journal first, then v4.
- The two citations that print as "[?]" in v4 (v4 pp. 1 and 3) are filled in the journal as van Kervel and Menkveld (2014) (pp. 2 and 4). So that slip is not in the journal. It appears in the later arXiv build.
- The member lists are Tables B.1 to B.3 in the journal (p. 31) and Tables 3 to 5 in v4 (v4 p. 26). The Appendix C diagram is Fig. C.1 in the journal (p. 32) and Figure 12 in v4 (v4 p. 27). Same content.
- Only Figs. 1 and 2 are printed in colour in the journal. Figs. 3 and 7 to 11 are in grey with line styles and markers, while v4 has them in colour. The text kept its colour words, "green line" (p. 11), "the cyan curve is a little higher than the red one" (p. 12), and "blue points" and "red points" (p. 20), which don't match the grey journal figures. In v4 they do.
- The journal's reference to Huang, Lehalle and Rosenbaum gives the volume as 10(509) (p. 33). v4 has 110(509), which is right.
- Copy editing aside (spelling, "orderbook" to "order book", Figure 7.a to Fig. 7(a)), I found no change in any number, parameter, equation, table value or caption. Figures 3, 8 and 11 carry the same curves in both. I read the other figures only in the journal this time. The values I had written from v4 still read the same off them. I tightened one (Fig. 7(a) at −0.7, now about −0.1 to −0.15) and added two (Fig. 8(b) at +0.7 and the flat α = 5 stretch in Fig. 11(b)), all from the journal figures.

## Slips I found
Each one is in the journal unless I say otherwise. Fixed means the version I name doesn't have it.
- Fig. 11(b)'s α = 10 curve is not monotone, and α = 5 is flat from τ = 2 to 3, while the text says the cost rises with τ and cites only Fig. 11(a) (p. 25). Both panels carry the same inner title "a) Latency cost VS Latency". In both versions.
- Fig. 3's caption names a market maker, a regional investment bank and an institutional broker, but the legend shows global banks, institutional brokers and HFT (p. 11). The text says the profile runs from −5 to +5 minutes (p. 10), but the axis is in trades from −100 to 400. In both versions.
- The text says Fig. 1(b) is imbalance just before a change in the book (p. 7), the caption says just before a trade (p. 6), and the axis is a percentage that does not read as a distribution. In both versions.
- The neutralised average in Fig. 2 is described for January to August 2013 in the text (p. 9) and 2013-01 to 2013-09 in the caption (p. 9). In both versions.
- In the definition of R(a) the denominator in the limit reads Q opposite plus Q opposite (p. 8). In both versions.
- The parameter list for Fig. 7(b) gives θ disc twice, as 3 and 0.5 (p. 20). One of them must be θ ins. In both versions.
- Section 4.1.1 says Appendix C explains the downward slopes on the left of Fig. 7 (p. 21). Appendix C is about the right side, at high positive imbalance (p. 32). In both versions.
- Section 4.1.3 says the controlled order always lives longer (p. 23). In Fig. 9 the two durations are equal over most of the range. In both versions.
- Fig. 10(b)'s caption says imbalance dependent intensities only, while the text says it shows both frameworks (p. 24), and the chart has one stay line and one cancel line. In both versions. New on this reading.
- A cross reference prints as "**" (pp. 21 and 23). In both versions.
- Two citations print as "[?]". Fixed in the journal (pp. 2 and 4), present in v4 only.
- Colour words in the text for figures printed in grey (pp. 11, 12 and 20). Journal only, fine in v4. New on this reading.
- Huang et al. volume printed as 10 (p. 33). Journal only, fixed in v4. New on this reading.
- The four Appendix A points above (price not moved when the bid runs out, the fill one event later than Section 3 says, the execution price branch, the remark's first order terms). In both versions. New on this reading.
- The abstract says the paper is the first to connect empirical evidence, a control model with adverse selection and the cost of latency (p. 1). The latency cost is only computed in the uncalibrated model, so the link to data is qualitative.

## Open questions
- Which fill convention and which price update the code used when the bid runs out. The appendix and Section 3 disagree, and Fig. 11's starting state Q Before = 1 sits right where the fill convention matters.
- The value of Δt, or whether the transition probabilities were normalised. With Δt = 1 they don't add to 1.
- Whether Fig. 10 uses the Fig. 11 starting queues. Fig. 10 says only "initial imbalance 0.5" and "same initial parameters" (p. 24). At 9 steps its value is about 0.5, against about 1.4 in Fig. 7(a) at imbalance 0.5 with 20 steps, so the starting queues likely differ. That's my inference.
- Why the imbalance dependent latency cost is flat or falls from τ = 2 to 3 at α = 5 and 10. The paper doesn't comment.
- Why the control acts at high positive imbalance (Fig. 8(b) under constant intensities, Fig. 9(c) under imbalance dependent ones) with almost no gain in value. Not discussed.

## What it means for my work (my own inference)
- It does not test the Moallemi and Sağlam closed form, and it does not cite their 2013 paper. It cites Moallemi's 2014 Paris talk on queue value (p. 3) and calls that framework linear (p. 16).
- Its cost of latency is a different quantity. It is lost control value for a trader who reacts every τ book events, in a model with no Brownian price and a free α. M&S's cost comes from a price set before the order lands. Neither one maps onto the other, so I can't use Fig. 11 as a benchmark for 02. The Appendix A slips make that more true, not less, since I can't rebuild their numbers exactly from what is printed.
- The point I take is about conditioning. In this model the value of acting fast depends on the imbalance at the time, and the AstraZeneca fills show members care about it. M&S's Brownian bid has no such state. If 02 ever splits its cost curve by imbalance, that would be a new question, so it would have to be written down before any data is looked at, or go to BACKLOG.md. I'm not adding it to 02's registered plan.
- No change to the 02 plan. The journal reading changes nothing in this section.

## Used in
02 literature check (no preregistration yet).

## Version history of this note
- 2026-11-30: read arXiv v4 in full. Appendix A not checked line by line.
- 2026-12-03: arXiv still listed v4 as the latest version. The journal version isn't open access on World Scientific, so the slips couldn't be checked against it then.
- 2026-12-03: read the journal version in full, checked Appendix A line by line, moved page numbers to the journal's, and added the comparison with v4 above.
