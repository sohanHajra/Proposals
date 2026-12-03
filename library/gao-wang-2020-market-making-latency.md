# Gao & Wang (2020), Optimal Market Making in the Presence of Latency

## Citation
Xuefeng Gao and Yunhan Wang (2020). *Optimal market making in the presence of latency*. Quantitative Finance 20(9):1495 to 1512. [doi:10.1080/14697688.2020.1741670](https://doi.org/10.1080/14697688.2020.1741670). Received 2019-06-03, accepted 2020-03-06, published online 2020-04-20. Preprint arXiv 1806.05849, version 3 of 2020-03-17.

## Version read
I first read the arXiv version 3 (38 pages). On 2026-12-03 I read the published article in Quantitative Finance from a copy I hold, and compared it with v3. Every page number in this note is now the journal's (pp. 1495 to 1512). Where an arXiv label differs I give it in brackets. The section near the end on the published version says what changed between the two.

## Reading depth
I read the arXiv v3 all the way through, main text and Appendices A to C, and went back on 2026-11-30 for the proofs and the four figures.

On 2026-12-03 I read the published article all the way through. That was Sections 1 to 6, Tables 1, 2 and A1, Figures 1 to 4, the reference list and Appendices 1 to 3. I followed every step of the proofs in Appendix 2 (Theorems 4.1, 4.2 and 4.3 and Lemma A.1) and what each step rests on. A few steps I worked out myself. These were the conditional profit behind Theorem 4.1(a), the ratio bound (A18) in part (c), the recursion (A25) and the bound on N_min, and the estimator in Appendix 3. For the rest I followed the argument without rederiving it, the backward induction in the proof of Theorem 4.2 included. I read the system dynamics (A4) to (A11) but didn't check each one term by term. I compared the published text with v3 word by word and every number in both, and set the four figures side by side. Values I give from the figures are read off the charts and approximate.

## Core idea
A market maker in a large tick stock quotes one unit on each side every Δt, and every quote lands a fixed latency Δτ later. The price is a symmetric one tick random walk with jumps at rate λ. Quotes fill either from "uninformed" market orders at rate λ+ or λ− while the price stays put, or because the price jumps through them. The paper sets this up as a Markov decision problem and asks when making markets pays and how latency hurts (pp. 1495 to 1497).

## Model and its assumptions
- Spread fixed at one tick. Mid price a compound Poisson walk. Latency fixed and shorter than the quoting period. The number of quotes is N = ⌊(T − Δτ)/Δt⌋ (p. 1497).
- An ask that lands at or below the bid fills at the bid. Otherwise it fills when the bid jumps through it, which plays the role of adverse selection, or after an exponential time at the best ask with rate λ+ (p. 1498).
- No queue, no order book state, no competing makers, risk neutral, inventory bounds (pp. 1497, 1499 to 1500). The authors say λ± may depend on λ and on the latency, and that this wouldn't change the results in Section 4 (p. 1498).

## Main results
- The value of a zero latency order is linear in its fill probability. For a limit order the coefficient is λ±/(λ± + λ/2) − 0.5, so the sign is set by λ± against λ/2. An order that crosses is worth −0.5 ticks (Theorem 4.1(a), equation (9), pp. 1500 to 1501). An order with latency is worth the zero latency value averaged over where the price drifts during the delay (Theorem 4.1(b)). All order values are at most zero if and only if λ± ≤ λ/2 (Theorem 4.1(c)).
- The value function splits into wealth, inventory marked at the mid, and a term g_i in inventory and resting orders, in which the order values act as the one period reward (Theorem 4.2, equations (12) to (14), p. 1501).
- If both λ+ and λ− are at most λ/2 the expected profit is zero for any N. If both are above λ/2 it is zero for N below some N_min and positive from there on (Theorem 4.3, p. 1502). The mixed case can go either way (p. 1502).
- Calibrated to GE on Nasdaq on 2016-10-03, 10:00 a.m. to 4:00 p.m., from LOBSTER data. Spread one tick 88.236% of the time, two ticks 11.757%, three or more 0.007% (Table 1, p. 1503). Average queues at the best ask and bid of 8758 and 7727 shares. λ of 1.56 jumps a minute, uninformed flow of 1.25 a minute per side, taken as half the total. The numerical work uses λ+ = λ− = 0.7 λ+_GE = 0.875 a minute unless stated (pp. 1502 to 1503).
- Table 2 (p. 1504) gives the value in dollars of a new ask at δ+ = 0 to 4 with Δt = 4 s. At Δτ = 0.2 s the values are 1.48 × 10⁻³, 7.36 × 10⁻⁵, 1.31 × 10⁻⁶, 1.91 × 10⁻⁸ and 1.27 × 10⁻⁹. At Δτ = 0.8 s they are −2.79 × 10⁻³, 4.58 × 10⁻⁵, 1.20 × 10⁻⁶, 1.76 × 10⁻⁸ and 6.49 × 10⁻¹⁰. So the best quote moves one tick back from the touch as latency grows (pp. 1503, 1505).
- Appendix 3 [Appendix C in v3] is the empirical part that matters for me. They insert 500 artificial, infinitely small bids a day at the best bid in GE's Nasdaq book for 2016 Q4, delayed by a fixed latency, and track them under the exchange's matching rules, by a procedure they call similar to Moallemi and Yuan (2017). Orders whose price moves during the delay are dropped. Among the rest that fill before the bid moves up, a fill with no down move is Type I and one with a down move is Type II. From (A26) they estimate λ− as n1 λ/(2 n2). The ratio λ−/(0.5λ) falls from 1.07 at 0 ms to 1.04 at 10 ms, 1.03 at 50 ms, 1.02 at 100 ms, 1.00 at 500 ms, 0.97 at 1000 ms and 0.94 at 2000 ms, averaged over the quarter (Table A1, pp. 1511 to 1512).

## The figures
- Figure 1 (p. 1498) is the timing diagram, a quote sent at each decision time and landing Δτ later.
- Figure 2 (p. 1504) is one simulated path of the optimal quotes and inventory, with inventory bounds of −4 and 4, Δτ of 0.02 s, Δt of 1 s and T of 600 s. The text gives 129 ask orders and 35 bid orders sent, 13 of each filled, and at 450 s an inventory of −2 with quotes (δ+, δ−) = (4, 0) (p. 1503). The chart matches that. An illustration, with nothing to carry over.
- Figure 3 (p. 1504) is the value of a resting ask against latency when uninformed flow is weak, λ+ = λ− = 0.4 λ+_GE, below 0.5 λ_GE. At the best ask it falls close to a straight line, from zero to about −0.0195 dollars, about minus 2 cents, near 10 seconds. One tick behind it falls only to about −0.001 dollars by 10 seconds.
- Figure 4 (p. 1505) is the maker's expected profit against latency from 0 to 0.5 s, with inventory bounds of −2 and 2, Δt of 0.5 s and T of 90 s. With λ+ = λ− = 0.7 λ+_GE it starts at about 2.4 × 10⁻³ dollars, a quarter of a cent, falls almost in a straight line to near zero by about 0.16 s, and then stays just above zero out to 0.5 s. With λ+ = λ− = 0.5 λ_GE it is zero at every latency, as Theorem 4.3 says.

## The proofs
- Theorem 4.1 is the one the rest leans on (Appendix 2, A.3, pp. 1507 to 1509). With no latency, an ask at the best price is filled either by an uninformed buyer or by the price jumping through it, and the chance that the uninformed buyer comes first is λ+/(λ+ + λ/2). The proof gets this from the embedded jump chain of a Markov chain on price and a flag for whether an uninformed buy has arrived since the last jump, plus optional sampling on the martingale price. I checked why the conditioning on a fill before t2′ doesn't bias the split. Each visit to the order's level ends in an uninformed fill, a jump through, or a jump away, in proportions that don't depend on how long the visit took, so which way it fills is independent of when. The flag at time 0 has to start at zero, which needs the convention that the zeroth jump time is 0. The paper doesn't state it. Part (b) averages over the drift during the delay, by stationary and independent increments of price and uninformed arrivals. Part (c) controls the tail of the price change through the ratio of neighbouring probabilities, which (A18) caps at λt1′/(2δ+). I redid that bound and it holds.
- Theorem 4.2 is backward induction on the Bellman equation, with the value split into wealth, marked inventory and a function of inventory and resting orders (A.4, p. 1509).
- Theorem 4.3 builds a simple policy that quotes every other period and cancels in between, so inventory stays in −1 to 1. It shows the policy earns money over enough periods when uninformed flow beats half the jump rate, using Lemma A.1 [Lemma B.1 in v3], that profit never falls as the number of periods grows (A.5, pp. 1509 to 1511). Without that, every order value is at most zero, so profit is zero. I redid the recursion (A25) and the upper bound on N_min from it. The bound uses ceilings where the argument needs a strict inequality, so in the edge case where the log ratio is a whole number it is off by one period. That doesn't matter for anything.
- I found no gap in the steps I followed beyond the unstated convention above.

## Limits
- One stock. The empirical part is an illustration, with no standard errors. Table A1 averages over days that, the authors say, vary.
- Dropping orders whose price moves during the delay conditions on the delay going well, so the ratio leaves out the staleness cost Moallemi and Sağlam focus on.
- Slips, as printed in the published version.
  - Figure 4. The text says the number of quotes is fixed at N = 599 (p. 1505). The caption gives Δt of 0.5 s and T of 90 s, which by N = ⌊(T − Δτ)/Δt⌋ gives 180 at zero latency and 179 for any latency in the chart. 599 fits Figure 2's setup instead. Not fixed in the published version.
  - Figure 2. The text says the maker quotes every second "in a 100 min window" (p. 1503), but the caption and the time axis give T = 600 s, ten minutes. v3 has the same 100 minute wording. I missed this one in my first reading.
  - Proof of Theorem 4.3. It says N_min exists because P is a nonincreasing function of N by Lemma A.1 (p. 1510), but Lemma A.1 proves nondecreasing, which is what the argument uses. Also in v3, also missed the first time.
  - Appendix 3. "bid bids" (p. 1511). Not fixed.
  - The equation in the estimation appendix was numbered (B1) in v3, the same label as an equation in the proof of Theorem 4.1. Fixed. It is (A26) in the published version, and the proof's equation is (A12).
  - Two typos the copy edit added, "a surge the flow of market orders" (p. 1496) and "bide sides" (p. 1497).

## What it means for my work (my own inference)
- It is not a test of the Moallemi and Sağlam closed form. The trader, the price model and the measured quantity all differ.
- It is the closest precedent I've found for replaying delayed limit orders through a real Nasdaq book with infinitely small orders under the matching rules. That is the method 02 plans to use, so I cite it as the method's precedent.
- Their filter on orders that kept their price is a choice I should not copy. 02's cost comes from exactly those orders.
- From (A26), λ−/(0.5λ) is just n1/n2, fills with no down move over fills with one. So Table A1 says that among delayed bids that kept their price and filled before the bid rose, the share of adversely filled ones rises with latency, from about 0.48 at 0 ms to about 0.52 at 2000 ms (my arithmetic from the printed ratios).
- In Figure 3 the cost of a stale order at the best price grows close to linearly with latency, not like √Δt. That comes from their one tick jump price, not from data, so it says nothing about real books. It is still a reminder that the √Δt shape in Moallemi and Sağlam rests on Brownian prices.

## Open questions
- How the 500 insertion times a day were drawn, and whether an inserted order joins the back of the queue at its level. The paper says only "randomly" and "under the matching rule of the exchange" (p. 1511). 02 has to choose both, so this paper doesn't settle either.
- Whether 599 or the caption is right in Figure 4, and 100 minutes or 600 s in Figure 2. Only the authors can say. Neither changes a theorem or Table A1.
- How large the day to day spread behind Table A1 is. No dispersion is given, so I can't tell whether 1.07 against 1.04 is more than noise.
- Whether the Type I and Type II split would look different if orders whose price moved during the delay were kept. That is close to the question 02 asks, and the paper doesn't touch it.

## Used in
02 literature check (no preregistration yet).

## Published version, compared on 2026-12-03
Earlier on 2026-12-03 I checked that arXiv still had v3 of 2020-03-17 as the latest version, and found the journal article behind a paywall with no supplement. Later that day I read the published article in full and compared it with v3.

What I found.
- Nothing in the model, the theorems, the proofs, the data or the results changed. Every number in the text and tables is the same in both. Tables 1 and 2 and the ratios in Table A1 match v3 exactly, and the four figures are the same charts.
- Labels changed. The appendices are Appendix 1 (A.1, A.2), Appendix 2 with the proofs (A.3 to A.5) and Appendix 3 on estimation, where v3 had A, B and C. Lemma B.1 is Lemma A.1, Table 3 is Table A1, and the proof equations (B1) to (B14) are (A12) to (A25). Equations in the main text are numbered (1) to (15) instead of by section, so v3's (3.1) is (8) and (4.3) is (11).
- The rest is copy editing, a keywords line, received and accepted dates, funding grant numbers, and references brought up to date (Baron et al. now 2018, 54(3), O'Hara et al. 2018, 9(1), Gomber and Haferkorn now cited in Business and Information Systems Engineering). Small fixes include "forth quarter" to "fourth quarter" and "Kearn" to "Kearns".
- Of the slips I had listed, only the duplicate (B1) label is fixed. N = 599 and "bid bids" are still there. Two more were in v3 all along and I had missed them, the 100 minute window and the nonincreasing in the proof of Theorem 4.3. The copy edit added two typos. All are listed under Limits.
- Two of my own slips are fixed in this note. I had written the Figure 3 and Figure 4 flows as multiples of λ (0.4λ, 0.7λ), where the paper has multiples of λ+_GE, 1.25 a minute, for the weak and strong cases. The no profit case in Figure 4 is 0.5 λ_GE as before. Page references have moved from v3's pages to the journal's.
- For 02 nothing changes. The replay is still the method's precedent, the filter is still one not to copy, and the shape in Figure 3 is still a model artefact.
