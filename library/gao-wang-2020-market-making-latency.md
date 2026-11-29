# Gao & Wang (2020), Optimal Market Making in the Presence of Latency

## Citation
Xuefeng Gao and Yunhan Wang (2020). *Optimal market making in the presence of latency*. Quantitative Finance 20(9). I read the arXiv version 3 of March 17, 2020 (arXiv 1806.05849), 38 pages. Page numbers below are from it.

## Reading depth
I read the main text, Sections 1 to 6, all the way through, and Appendices A and C in full. I did not work through the proofs in Appendix B. Numbers I quote come from the text and tables. I didn't read values off Figures 2 to 4.

## Core idea
A market maker in a large tick stock quotes one unit on each side every Δt, and every quote lands a fixed latency later. The price is a symmetric one tick random walk with jumps at rate λ. Quotes fill either from "uninformed" market orders at rate λ+ or λ− while the price stays put, or because the price jumps through them. The paper sets this up as a Markov decision problem and asks when making markets pays and how latency hurts (pp. 1 to 5).

## Model and its assumptions
- Spread fixed at one tick. Mid price a compound Poisson walk. Latency fixed and shorter than the quoting period (pp. 5 to 6).
- An ask that lands at or below the bid fills at the bid. Otherwise it fills when the bid jumps through it, which plays the role of adverse selection, or after an exponential time at the best ask with rate λ+ (p. 7).
- No queue, no order book state, no competing makers, risk neutral, inventory bounds (p. 10).

## Main results
- The value of a zero latency order is linear in its fill probability, with the sign set by λ+ against λ/2 (Theorem 4.1, p. 12). An order with latency is worth the zero latency value averaged over where the price drifts during the delay.
- Making markets can only pay when uninformed flow beats half the jump rate, and then only over enough quoting periods (Theorem 4.3, p. 15).
- Calibrated to GE on Nasdaq on October 3, 2016, from LOBSTER data. Spread one tick 88.236% of the time, λ of 1.56 jumps a minute, uninformed flow of 1.25 a minute per side (pp. 16 to 17, Table 1).
- Appendix C is the empirical part that matters for me. They insert 500 artificial, infinitely small bids a day at the best bid in GE's Nasdaq book for 2016 Q4, delayed by a fixed latency, and track them under the exchange's matching rules, as Moallemi and Yuan (2017) do. Orders whose price moves during the delay are dropped. From the split between fills with and without a price move they back out λ−/(0.5λ), which falls from 1.07 at 0 ms to 1.04 at 10 ms, 1.03 at 50 ms, 1.02 at 100 ms, 1.00 at 500 ms, 0.97 at 1,000 ms and 0.94 at 2,000 ms (Table 3, p. 38).

## Limits
- One stock. The empirical part is an illustration, with no standard errors.
- Dropping orders whose price moves during the delay conditions on the delay going well, so the ratio leaves out the staleness cost Moallemi and Sağlam focus on.
- Small slips. The equation in Appendix C is numbered (B1). "bid bids" on p. 38.

## What it means for my work (my own inference)
- It is not a test of the Moallemi and Sağlam closed form. The trader, the price model and the measured quantity all differ.
- It is the closest precedent I've found for replaying delayed limit orders through a real Nasdaq book with infinitely small orders under the matching rules. That is the method 02 plans to use, so I cite it as the method's precedent.
- Their filter on orders that kept their price is a choice I should not copy. 02's cost comes from exactly those orders.

## Used in
02 literature check (no preregistration yet).
