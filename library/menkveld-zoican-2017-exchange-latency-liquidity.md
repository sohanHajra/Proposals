# Menkveld & Zoican (2017), Need for Speed? Exchange Latency and Liquidity

## Citation
Albert J. Menkveld and Marius A. Zoican (2017). *Need for Speed? Exchange Latency and Liquidity*. Review of Financial Studies 30(4):1188-1228. [doi:10.1093/rfs/hhx006](https://doi.org/10.1093/rfs/hhx006). Received June 4, 2015, editorial decision November 15, 2016, advance access March 11, 2017.

Read in the published version, pp. 1188 to 1228. Page numbers in this note are the journal's own.

## Reading depth
I read it all the way through on 2026-12-02, the text, every footnote, Table 1, the six figures, Appendix A (the hare and tortoise picture), Table B1 and every proof in Appendix C, and the reference list. There is no data in the paper and no online appendix that I know of. I went through the proofs line by line but did not redo all of them. What I did recompute, by computer algebra and by hand, was equation (10) from equation (3), equation (6) against equations (3) to (5), the threshold in equation (8) against the quadratic in (A11) and the steps (A15) to (A20), the derivatives in (A41) to (A45), and every figure from the parameter values in its caption. Figure 5 matches what I get. Figures 3 and 6 don't, and neither does the threshold formula as printed; the details are below. Values I give from Figures 3 to 6 are read off the plots and approximate. I didn't rederive (A23) to (A35) or the Proposition 5 proof, (A49) to (A67), beyond following the steps.

## Core idea
A theory paper about the speed of the exchange itself, not the speed of a trader. Every order, fast or slow, spends the same time δ inside the exchange between arriving at the gateway and reaching the matcher. When news hits, a fast market maker races to cancel a stale quote and fast "bandits" race to hit it. A slower exchange means liquidity traders' orders already in the pipe are more likely to hit the quote first, which shields the market maker, but it also means more time for a second piece of news, which makes every trade riskier. Which effect wins depends on how much news there is per liquidity trader, so a faster exchange can widen the spread (abstract, pp. 1189 to 1190, 1205 to 1206).

## Model
- One asset, a price time priority limit order book, H > 2 high frequency traders and infinitely many liquidity traders (LTs) who only send market orders (pp. 1196 to 1197).
- HFTs have piecewise linear utility, losses weighted by γ > 1, equation (1), and can hold at most one unit (pp. 1196 to 1197).
- A message sent at t reaches the matcher at t + δ. News arrives with probability ατ in a period τ and moves the value by ±σ. A liquidity shock arrives with probability μτ, size σ′ > σ (p. 1197).
- At t = −1 HFTs quote. The first to arrive becomes the market maker (HFM), the rest are bandits (HFBs). A trigger event at t = 0, news or an LT, starts a race that ends at t = δ. Orders sent on the same event reach the matcher in random order, so each HFT is first with probability 1/H (pp. 1198 to 1199).
- At most one more event can happen inside δ. Two or more events are O(δ²) and set to zero, and δ ≤ 1/(α + μ) (p. 1199). So the whole model is first order in δ.
- Table 1 (p. 1201) lists the 20 states, their probabilities and payoffs. I checked that the probabilities add to one. The news branch gives α/(μ + α) and the LT branch μ/(μ + α).

## Main results
- Sure sniping equilibrium, Lemma 1 and Proposition 1 (pp. 1203 to 1204). HFBs always snipe after news, the HFM always tries to cancel. The half spread s* in equation (6) is set where HFM and HFB utility are equal, with 0 < s* < σ.
- Proposition 2, the main result (p. 1204). s* rises with exchange speed when α/μ (news per liquidity trader, N/LT) is below a threshold T(γ, H) and falls with speed above it. The threshold falls in γ and in H (Corollary 1, p. 1206).
- Two channels (p. 1205). Faster means less chance of a second news item, less payoff risk, so a lower spread. Faster also means fewer LT orders arriving inside δ to shield the stale quote, so more adverse selection and a higher spread.
- Corollary 2 (p. 1206). s* rises with σ, α, γ and H and falls with μ. The rise in H comes from switching off risk sharing (pp. 1207 to 1208).
- Corollary 4 (p. 1209). A faster exchange makes a larger share of trades HFT against HFT.
- Mixed sniping equilibrium, Proposition 3 (p. 1209). For γ above a threshold γ̄, bandits snipe with probability p ≤ p*, and the half spread is s** = σ(2 − δμ)/(2 − δμ + αδ(γ − 1)), equation (10). Here the spread always rises with speed (Proposition 4, p. 1210) and doesn't depend on H (Corollary 6).
- γ̄ falls in δ and in H (Proposition 5, p. 1211), so for a fast enough exchange the sure sniping case always holds (Corollary 7, p. 1212). Crossing between the two can make spread against speed hump shaped (p. 1214).
- Figure 3 (p. 1205) uses α = 0.6, γ = 2.5, σ = 1, H = 5, with μ = 0.30 (N/LT = 2, below the threshold) and μ = 0.15 (N/LT = 4, above). Read off the plot, the low N/LT half spread rises from about 0.775 at δ = 0.2 to about 0.786 near zero, and the high N/LT one falls from about 0.884 to about 0.880.
- Section 1 gives real exchange latencies from Eurex for July 2015, average round trip gateway processing 0.37 ms (99th percentile 2.52 ms) and gateway to matcher 0.12 ms (99th percentile 0.96 ms) (p. 1195). NYSE latency fell from 350 ms in 2007 to 5 ms in 2009 (p. 1188).

## Limits
- No data. The comparative statics are signs, and the only numbers are the illustrations in Figures 3 to 6.
- One round of events, at most two events, first order in δ. There is no path of prices over the delay, so nothing like a √δ cost can appear.
- δ is the same for everyone. Trader speed is set aside on purpose (pp. 1191 to 1192), which is the opposite of 02, where only my own delay changes.
- The LT shield depends on LT orders entering the pipe at the same rate as everything else. On a real exchange the queue inside the gateway depends on traffic, which bunches around news (footnote 3, p. 1190, says as much).
- The hump shape needs a switch between equilibria and so depends on the risk aversion story.

## Slips and inconsistencies I found
- The threshold formula doesn't match the quadratic it comes from. The proof says the sign of ∂s*/∂δ is the sign of (A11), whose constant term has γ(H − 3) (p. 1218). Equations (8), (A12) and (A16) have γ(3 − H) (pp. 1204, 1219). Equation (A19) writes the root as m + √(m(m + 2c/b)), which is right for the quadratic in (A15), but (A12) and (8) put a factor 2 inside that, in effect 4c/b. At γ = 2.5 and H = 5, equation (8) gives 2.47, while the positive root of (A11) is 2.71. Working the sign of ∂s*/∂δ out numerically from equation (6), it switches near 2.71 as δ goes to zero, so (A11) is the one that agrees with (6). The sign result stands and both of Figure 3's examples (2 and 4) sit on the side the paper says under either number.
- (A10) is printed as ∂s*/∂δ, but it isn't the derivative of equation (6) as printed. Its sign switches where (A11) says it does, so I take it as a sign expression rather than the derivative.
- When I solve equations (3) to (5) for the half spread that equates the two utilities, I get something close to but not the same as equation (6). At Figure 3's values the two differ in the third decimal (0.810 against 0.808 at δ = 0.2), and at δ near zero my version's threshold is about 2.51 against 2.71. I may have misread a term in the long equations on p. 1202, so I hold this one loosely.
- I couldn't reproduce Figure 3's levels from equation (6). With the caption's values I get a low N/LT half spread of 0.808 at δ = 0.2 rising to 0.815 near zero, and 0.905 falling to 0.898 for high N/LT, against roughly 0.775 to 0.786 and 0.884 to 0.880 read off the plot. The directions match.
- I couldn't reproduce Figure 6 either (p. 1213; α = 0.45, μ = 0.5, σ = 1, δ = 0.5, H = 3). The HFB line in panel A matches equation (3) (0.138 at s = 0 and 0.035 at s = 0.7). The HFM line doesn't, about −0.61 at s = 0 on the plot against −0.47 from equation (4), and the crossing reads near 0.52 where equation (6) gives 0.458. In panel B, with γ = 10, equation (10) gives s** = 0.464 where the text and plot say about 0.7, equation (11) gives a negative p* (−0.05) where the paper says p* > 0, and the HFM's utility at s** is negative even with no sniping at all (−0.24 on my numbers). So panel B doesn't follow from the printed formulas at the printed values. Figure 5 (p. 1212), by contrast, matches. I get γ̄ of 2.08, 2.74 and 3.56 at δ = 1, 0.4 and 0.2 for H = 5, and 1.97, 2.56 and 3.30 for H = 20, which is what the plot shows.
- Section 3.4.1 says "the sniping-equilibrium region expands if one adds HFTs" (p. 1211). Proposition 5, the Figure 5 caption and the plot all say the mixed sniping region grows with H. The reasoning in the same paragraph is about sure sniping failing, so "sniping" should read "mixed sniping".
- The text after Corollary 1 says "the threshold increases with HFT risk aversion" (p. 1206). The corollary and Figure 4 say it decreases. The rest of the sentence argues for a decrease.
- (A18) prints ∂m/∂H as −2/((1 − γ)(H − 2)²) < 0. With γ > 1 that expression is positive. Differentiating (A17) gives −2/((γ − 1)(H − 2)²), which is negative, so the claim holds and the printed sign is a slip.
- Proposition 2 has N/LT ≤ T in case 1 and N/LT = T in case 3, so the equality case is claimed twice with different answers (p. 1204).
- The Lemma 1 proof says "from Equation (3), the HFB expected utility is negative for s ≤ 0" (p. 1216). It means the HFM and equation (4).
- The text cites Figure 1 as Eurex (2015, 20), the caption as Eurex (2015, 29) (p. 1194). Item 3 on p. 1195 calls gateway to matcher latency "gateway processing" latency, the name of item 2.
- Small things. Table 1 says "Ho event" for "No event" in state e5 (p. 1201). Figure 3's caption writes the threshold as T sub γ,N (p. 1205). (A23) has (n − 2) for (H − 2) and footnote 23 has 4μn (pp. 1220, 1225). Figure 4's caption says all its γ values are below γ̄ without giving the α, μ and δ that γ̄ depends on (p. 1207). Proposition 1 quotes the t = −1 prices around v₀ and Proposition 3 around v₋₁ (pp. 1204, 1209).

## What it means for my work (my own inference)
- It is not a test of the Moallemi and Sağlam closed form and doesn't cite Moallemi and Sağlam. It has no data and no √Δt. My "no direct test found in my search" stands.
- The delay in this model is common to everyone, and the cost of it falls on the market maker as the spread. In 02 only my trader is delayed and the market is taken as given. So the two are about different delays, and nothing here predicts the shape of my curve.
- One thing does carry over. The LT shield is a statement about who reaches a stale quote first. For the passive leg of 02, whether a resting order gets hit after a price move depends on what is already in flight. My replay can't see in flight orders, only the book after each event, so it treats the order of events as fixed. That is a limit of replaying a book, and this paper is a clean way to say why.
- In this model the spread itself depends on the exchange's latency, through N/LT. In 02 the spread is the denominator of r = σ√Δt/δ, where δ is Moallemi and Sağlam's spread, not this paper's latency. So when I compare r across symbols or venues, part of the spread differences could come from each venue's own latency and its mix of news and liquidity traders, not only from volatility. I don't plan to model that. It belongs in the limits.
- The Eurex numbers (p. 1195) are a useful reference for exchange side latency, a fraction of a millisecond on average with tails of a few ms. My shortest delay in 02 is 1 ms, the same order as those tails.
- No change to the 02 plan.

## Used in
02 literature check (no preregistration yet), as the model of exchange side latency and the spread.

## Open questions
- Is there a corrigendum for equation (8) or Figures 3 and 6? None found in my search so far. I haven't written to the authors and won't until 02 is released.
- Did Figures 3 and 6 come from an earlier version of the model? The working paper versions might show it.
