# Ma, Saggese & Smith (2025), The Effect of Latency on Optimal Order Execution Policy

## Citation
Chutian Ma, Giacinto Paolo Saggese and Paul Smith (2025). *The effect of latency on optimal order execution policy*. arXiv:2504.00846 [q-fin.MF]. I read version 2 of April 15, 2025, 22 pages. Page numbers below are from it. Preprint, not peer reviewed as far as I know. All three authors list Causify.AI as well as a university.

## Reading depth
I read it all the way through on 2026-11-30, every section, Appendix A with its lemmas, and every chart and table (Figures 1 to 15, Tables 1 and 2). Earlier I had only skimmed the HTML. I followed the derivations in Appendix A without redoing every line, but I did recompute a few things numerically, listed below, because some printed formulas did not match the charts. Chart values are read off and approximate.

## Core idea
One share to sell. The bid is a standard Brownian motion on a unit window, so prices and limit offsets are in units of volatility over the window (p. 4). At time 0 the trader picks a limit offset y above the bid, and the order lands after a fixed latency ℓ, a fraction of the window. If the bid has already passed y by then, the order is marketable and fills at the bid, paying the taker fee. Otherwise it rests and fills if the bid touches y before time 1 (p. 4). Repeating this over n child windows until a fill, with a forced market order at the end, gives a Markov decision problem with exponential utility as the risk penalty (Section 3).

## Main results
- Probability of a market fill: Φ(−y/√ℓ) (equation 1, p. 5). The limit has to be a multiple of √ℓ away for this to be small.
- Probability of a limit fill: an exact integral (equation 2) and a closed form approximation (equation 3, p. 5) said to work for ℓ below 0.2.
- Expected close given no fill (equation 5, p. 7) and the conditional density of the close, which moves from a normal shape for large y to a negated Rayleigh shape as y goes to zero (equations 6 and 7, pp. 7 to 8).
- Static repricing (Section 3.2): with a fixed offset, the chance of a fill within n children is 1 − (1 − 2Φ(−y))^n (p. 10, Table 1). Under indefinite repricing the expected execution price is zero, as a martingale requires (equation 8).
- The authors note that the ratio of spread to volatility drops out of the policy (Section 3.5, p. 15). My reading of why is that every fill and the forced end pay the same half spread.
- The optimal policy and a Monte Carlo study with maker fee −0.1, taker fee 0.1, spread 0.05 and latency 0.1 (p. 14 onward).

## What the charts and tables show
- Figure 1 (p. 5): market fill probability starts at 0.5 at y = 0 and falls faster for shorter latency.
- Figure 2 (p. 6): limit fill probability rises from about 0.44 at y = 0 to a peak of about 0.66 near y = 0.3 for the shortest latency shown, then falls. Longer latency lowers and flattens the peak.
- Figure 3 (p. 6): share of fills that are market fills, from just over 0.5 at y = 0 down to zero by y of 1 or so.
- Figure 4 (p. 7): expected close given no fill, about −1.23 near y = 0, about −0.8 at 0.5, −0.47 at 1 and −0.23 at 1.5. My own numbers match these, and barely change with latency.
- Figures 5 and 6 (p. 8): close price densities given no fill and given a fill for y of 0.0625, 0.5, 1 and 2. The y = 0.0625 curve given no fill peaks near 0.61 at −1, the Rayleigh shape the text describes.
- Table 1 (p. 10): fill probability within n children and share of market fills for y from 0.5 to 1.25, n of 5 or 10.
- Figure 8 (p. 14): the optimal offsets are small. For λ = 0.1 the first child is placed about 0.21 above the bid, falling to 0 at the last step. For λ of 0.5 and above the policy is 0 at every step.
- Figure 9 (p. 16): expected execution price by step against simulation, about +0.2 at step 1, −0.85 at step 2, then drifting apart by step 3 and 4 where few orders remain.
- Figure 10 (p. 16): standard deviation of net reward by step.
- Table 2 (p. 17): share of orders filled at each step. 0.809 at step 1 and 0.157 at step 2 for λ = 0.1, 0.920 and 0.077 for λ = 0.5 and 0.7, which are identical columns.
- Figures 11 to 13 (pp. 17 to 18): as λ goes from 0.1 to 0.7, the standard deviation of net reward falls from about 0.67 to 0.45, the share of market orders rises from about 0.24 to 0.54, and mean net profit falls from about +0.033 to about −0.027, flat from λ = 0.5 on.
- Figures 14 and 15 (p. 20): the approximations against exact values at ℓ = 0.05. Figure 14's curves overlap, with a peak of about 0.665 near y = 0.3. In Figure 15 the approximation runs a little high near y = 1.

## Checks I ran
I recomputed the limit fill probability from equation 2 by numerical integration and by a 40,000 path simulation, for ℓ of 0.05 and 0.1 and y of 0.25, 0.5 and 1. Both agree with each other. They also agree with equation 3 once the sign of its second term is flipped to minus, which is what Lemma 8 derives (p. 19). With the plus sign as printed, equation 3 gives 0.704 at ℓ = 0.1, y = 0.25, where the exact value is 0.556. At y = 0 the printed form plus the market fill probability comes to more than one. Figure 14's curve matches the minus version (0.442 at y = 0, peak 0.667 at y = 0.31 for ℓ = 0.05 in my numbers), so the charts look right and the slip is in the printed formula.

## Slips I found
- Equation 3 (p. 5): sign of the correction term, as above.
- Equation 5 (p. 7): as printed, the numerator is negative and an outer minus sign makes the expected close positive, which contradicts Figure 4. The last term also lacks the factor y that E[B1 | limit fill] = y puts there. Written out from the martingale identity the paper states, I get values that match Figure 4.
- Equation 16 (p. 13): the Gaussian factor reads e^(−λ²ℓ/2). Completing the square gives e^(+λ²ℓ/2), which is also what equation 26 uses. The numerical effect is small (0.0467 against 0.0471 at λ = 0.3, ℓ = 0.1, y = 0.5).
- Table 1 and the text on p. 10 use a different market fill rule from equation 1. The share of market fills in Table 1 equals 2Φ(−y/√ℓ)/2Φ(−y), and the "crossing in the first 10%" probability of 0.033 for y = 0.674 is 2Φ(−y/√ℓ). That is the chance the price touches y during the delay, not the chance it is past y when the order lands. The fill probability in Table 1 also ignores latency altogether.
- On p. 10 the chance that no child fills at y = 2/3 and n = 5 is given as about 0.033. I get about 0.030.
- Figure 8's horizontal axis is labelled lambda, but it is the step, with λ in the legend. Figure 12's axis says theta.
- Figure 10's reference curve is described as a rescaled √x, but it is zero at step 1 and grows like √(x − 1).
- Figure 4 does not say which latency it uses. As my check shows, it hardly matters.

## What it means for my work (my own inference)
- It does not test the Moallemi and Sağlam closed form, does not cite M&S 2013, and uses no data. Its references on latency are Cartea and Sánchez-Betancourt and Gao and Wang.
- It sits in the same family as M&S, Brownian price, a fixed latency, one share, a limit order that goes stale before it lands. The √ℓ scale in Φ(−y/√ℓ) is the same σ√Δt scale that drives the M&S formula. Its trader differs, though. It reprices on a coarse grid of child windows with latency as a share of each window, while the M&S trader repegs every slot of length Δt with latency equal to the slot. It reports fill probabilities and a risk adjusted value, not a cost of latency against the cost of immediacy. So I can't read an M&S prediction off it, and nothing in it agrees or disagrees with M&S on data.
- The one useful piece for 02 is equation 1, a plain prediction about how often an order priced y above the bid is already marketable when it lands. That can be checked on a real book with the same delayed order replay 02 plans. It isn't part of 02's question, so if I want it I write it down as a secondary check before any data is pulled, or leave it in BACKLOG.md. I am not adding it tonight.
- If I ever quote its formulas, I use equation 2 or equation 3 with the corrected sign, not equation 3 as printed.
- No change to the 02 plan.

## Used in
02 literature check (no preregistration yet).

## Version check, 2026-12-03
arXiv still lists v2 of April 15, 2025 as the latest version, the one I read, with no journal reference. Reading depth unchanged.
