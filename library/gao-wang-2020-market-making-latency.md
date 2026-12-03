# Gao & Wang (2020), Optimal Market Making in the Presence of Latency

## Citation
Xuefeng Gao and Yunhan Wang (2020). *Optimal market making in the presence of latency*. Quantitative Finance 20(9). I read the arXiv version 3 of March 17, 2020 (arXiv 1806.05849), 38 pages. Page numbers below are from it.

## Reading depth
I read the main text, Sections 1 to 6, all the way through, and Appendices A and C in full. On 2026-11-30 I went back for the parts I had left. I worked through the proofs in Appendix B (Theorems 4.1, 4.2 and 4.3 and Lemma B.1), following each step and what it rests on without rederiving every line, and I read all four figures. Values from the figures are read off the charts and approximate.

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

## The figures
- Figure 1 (p. 6) is the timing diagram, a quote sent at each decision time and landing Δτ later.
- Figure 2 (p. 19) is one simulated path of the optimal quotes and inventory, with Δτ of 0.02 s, Δt of 1 s and T of 600 s. An illustration, with no numbers to carry over.
- Figure 3 (p. 20) is the value of a resting ask against latency when uninformed flow is weak (λ+ = λ− = 0.4λ). At the best ask it falls close to a straight line, from zero to about minus 2 cents at 10 seconds. One tick behind, it stays close to zero.
- Figure 4 (p. 21) is the maker's expected profit against latency. With λ+ = λ− = 0.7λ it starts at about a quarter of a cent over the 90 seconds and falls to around zero within roughly 0.2 seconds. With 0.5λ it is zero at every latency, as Theorem 4.3 says.

## The proofs
- Theorem 4.1 is the one the rest leans on. With no latency, an ask at the best price is filled either by an uninformed buyer or by the price jumping through it, and the chance that the uninformed buyer comes first is λ+/(λ+ + λ/2). The proof gets this from the embedded jump chain of a two state Markov chain and optional sampling on the martingale price. Latency then just averages that value over where the price drifts during the delay, by stationary increments.
- Theorem 4.2 is backward induction on the Bellman equation, with the value split into wealth, marked inventory and a function of inventory and resting orders.
- Theorem 4.3 builds a simple policy that quotes every other period and shows it earns money over enough periods when uninformed flow beats half the jump rate, using Lemma B.1 (profit never falls as the number of periods grows). Without that, every order value is at most zero, so profit is zero.
- I found no gap in the steps I followed. Parts of Theorem 4.3's bound on the minimum number of periods run past what I needed and I read them more quickly.

## Limits
- One stock. The empirical part is an illustration, with no standard errors.
- Dropping orders whose price moves during the delay conditions on the delay going well, so the ratio leaves out the staleness cost Moallemi and Sağlam focus on.
- Small slips. The equation in Appendix C is numbered (B1). "bid bids" on p. 38. The text for Figure 4 says the number of quotes is fixed at N = 599 (p. 20), but its caption gives Δt of 0.5 s and T of 90 s, which comes to about 180. 599 fits Figure 2's setup instead, so one of the two looks wrong.

## What it means for my work (my own inference)
- It is not a test of the Moallemi and Sağlam closed form. The trader, the price model and the measured quantity all differ.
- It is the closest precedent I've found for replaying delayed limit orders through a real Nasdaq book with infinitely small orders under the matching rules. That is the method 02 plans to use, so I cite it as the method's precedent.
- Their filter on orders that kept their price is a choice I should not copy. 02's cost comes from exactly those orders.
- In Figure 3 the cost of a stale order at the best price grows close to linearly with latency, not like √Δt. That comes from their one tick jump price, not from data, so it says nothing about real books. It is still a reminder that the √Δt shape in Moallemi and Sağlam rests on Brownian prices.

## Used in
02 literature check (no preregistration yet).

## Version check, 2026-12-03
arXiv still has v3 of March 17, 2020 as the latest version, the one I read. The published article, Quantitative Finance 20(9):1495 to 1512, doi:10.1080/14697688.2020.1741670, is behind a paywall on Taylor and Francis (no free or open access, no supplemental file), and the author's page links only arXiv and the publisher. I haven't read the published version, so the N = 599 slip and the other small slips may or may not be fixed there. Reading depth unchanged.
