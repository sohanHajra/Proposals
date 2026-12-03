# Kirilenko, Sowers & Meng (2013), A Multiscale Model of High-Frequency Trading

## Citation
Andrei Kirilenko, Richard B. Sowers and Xiangqian Meng (2013). *A multiscale model of high-frequency trading*. Algorithmic Finance 2(1):59-98. [doi:10.3233/AF-13017](https://doi.org/10.3233/AF-13017). Working paper version SSRN 2046199, dated April 25, 2012.

Read in the published version, the IOS Press PDF, pp. 59 to 98. Page numbers in this note are the journal's own. Some listings, an Illinois faculty page among them, give the pages as 59 to 89, but the article runs to p. 98 and the publisher's record says 59 to 98. The publisher's copy is now behind a paywall at Sage. I read the open copy IOS Press used to serve, through the Internet Archive.

## Reading depth
I read it all the way through on 2026-12-03, Sections 1 to 8, Figures 1 to 3, Table 1 and the reference list. I read Appendices A to D (the proofs) but didn't check them line by line. I followed Lemma A.1, the proof of Lemma 7.5 and the outline of the Theorem 7.6 proof, and skimmed the long estimates in Appendix B and the CIR bounds in Appendix D. There is no data in the paper. By hand and by short scripts I recomputed the simulation parameters on p. 69, the theoretical variances and relative errors in Table 1, the expansion in Remark 4.5 (equations (31) to (34)), the scale in Proposition 5.1 against that heuristic, the mean in Lemma 7.5, and the algebra from (50) to (51) and on to (2). I didn't rederive Propositions B.5 or C.1 or the CIR lemmas. I didn't read values off Figures 1 to 3 beyond what their captions say.

## Core idea
A probability paper, not an economics one. Nobody optimises and nobody is informed (p. 74). One side of the book is a queue at the best price. Slow liquidity traders add and remove liquidity at rates that make the queue drain at a steady speed, so it empties after a fixed time of order δ², where δ is the tick. Each time a queue empties the midpoint moves one tick, and the steady drain is set up so that the price is diffusive on the macroscopic scale. High frequency traders add and remove liquidity much faster, on a time scale ε, and in balance, so they don't change the average emptying time but add noise to it. That noise in the emptying times feeds through to the variance of the price. The headline is that HFT raises volatility by an amount the model pins down in terms of its scales (abstract, pp. 59 to 61).

## Model
- Three time scales (p. 60). Macroscopic, where price moves are of order 1. The tick δ, which also sets the slow traders' time scale. And ε, the high frequency traders' time scale, with ε small next to δ².
- Slow traders (Section 3, pp. 62 to 63). The queue starts at qδ^ι. Orders of size δ^ν∘ arrive at rate δ^(−γ∘)λ⁺_L and leave at rate δ^(−γ∘)λ⁻_L, generator (3). With ℓ = λ⁻_L − λ⁺_L > 0 the queue drains, and choosing ι = 2 + ν∘ − γ∘, equation (10), makes it empty at about δ²T̂ with T̂ = q/ℓ, equations (11) and (12). Lemma 3.1 proves this under γ∘ > 2, equation (13).
- Fast traders (Section 4, pp. 64 to 65). Orders of size ε^ν arrive at rate ε^(−γ)λ⁺ and leave at rate ε^(−γ)λ⁻, where λ⁺ and λ⁻ are CIR processes with the same mean λ̄, mean reversion α±/ε and vol of vol σ±/√ε, equation (14). So the rates relax on a time of order ε (Remark 4.1, p. 65), which the authors read as how fast HFTs react. Feller's condition (15) keeps the rates positive.
- The HFT noise has size ε^ς with ς = min{1/2 + ν − γ, ν − γ/2}, equation (24) on p. 66. Regime 1 (γ < 1): the Poisson timing of orders dominates. Regime 2 (γ > 1): the randomness of the rates dominates, read as bursts of HFT activity (Remark 4.3, pp. 66 to 67). Regime 3 (γ = 1): both at once.
- With both kinds of trader the queue is approximately qδ^ι − δ^(ν∘−γ∘)ℓt + ε^ς σ̄√λ̄ times a Brownian motion, equation (28) on p. 66. The emptying time is then the first passage of a Brownian motion with drift to zero (Remark 4.5, p. 67).
- The joint limit in δ and ε is organised by a directed system, Definition 4.6 (p. 68), which asks for ε^ς ≫ δ^(ν∘−γ∘/2) (the HFT term beats the slow traders' own Poisson noise, (29)), ε^ς ≪ δ^(1+ν∘−γ∘) (the HFT correction stays small, (37)) and ε ≪ δ² (the HFT rates settle before the queue empties, (19)).
- Section 7 (pp. 71 to 72) puts a bid and an ask queue side by side, independent, each restarting at qδ^ι after every price change. The price moves down if the bid empties first and up if the ask does.

## Main results
- Proposition 5.1 (p. 69). The scaled error in the emptying time, ξ, is asymptotically Gaussian with standard deviation σ̄√(λ̄T̂)/ℓ, written as σ̄√(λ̄q)/ℓ^(3/2). So the emptying time is about δ²T̂ plus δ^(1−ν∘+γ∘)ε^ς times that Gaussian. This matches the standard first passage heuristic in Remark 4.5 (my check).
- Corollary 7.2 (p. 72). Up and down moves are equally likely in the limit.
- Theorem 7.6 and equation (50) (p. 73). The quadratic variation of the price is about t/T̂ minus (κ̌/δ²) m t/T̂², where m < 0 is the mean of the minimum of two scaled Gaussians from Lemma 7.5. So HFT adds to the variance rate.
- Equation (51) and its restatement (2) (pp. 61, 73). The excess is proportional to (volatility of the HFT arrival rate) times √(rate at which slow traders drain the queue) times tick² divided by (initial queue size)^(3/2). I checked the algebra from (50) to (51) and from (51) to (2) and it holds.
- Section 6 (pp. 69 to 70) simulates the queue with δ = 0.3, ε = 0.01, ν∘ = 0.001, γ∘ = 5, q = 100, λ⁺_L = 1, λ⁻_L = 9 or 2, λ̄ = 40 or 100, γ = 1.5, ν = 0.001. T̂ is 12.5 (λ⁻_L = 9) or 100 (λ⁻_L = 2), and the queue should empty at T̂δ² = 1.125 in the first case (equation (44), p. 69). Table 1 (p. 70) compares 1,000 simulated values of ξ against Proposition 5.1. Relative errors in the variance are 3.08%, 0.71%, 12.34% and 1.53%. The authors put the skew in the λ⁻_L = 2 histograms down to the HFT rates having longer to settle (p. 70). Figure 3 switches off the rate randomness and the histogram becomes more symmetric.
- The simulations check Proposition 5.1 only. There is no simulation of the price or of Theorem 7.6.
- The conclusion suggests an "HFT premium" in the volatility of stocks HFTs trade, and in option prices (pp. 62, 74). It is a suggestion, not tested.

## Limits
- No data and no calibration. Every number in the paper is a simulation input.
- No trader has a strategy, a position or a delay. HFTs are a balanced noise source in the queue, the same in both directions. There is no HFT inventory in the model despite what the title might suggest.
- The queues restart at a fixed size after each price change (p. 61 and p. 71 call this a major oversight), and the bid and ask are independent.
- HFT is set up to be a small correction to the slow traders. The authors say so and add that the obvious place to look for an effect is therefore the volatility (p. 62). The result is a perturbation, not a statement about markets where HFT is most of the flow.
- The limit is in two small parameters with several conditions between them. At the simulation's values my own arithmetic gives ε^ς ≈ 99.5 against δ^(1+ν∘−γ∘) ≈ 123, so condition (37), which asks for the first to be much smaller, holds only by a factor of about 1.2. With ς ≈ −0.999 at those values, smallness comes from the δ powers rather than from ς > 0, which is how p. 74 frames it. Plugging the same values into (50) with equal bid and ask, I get the HFT term at about 13% of the base variance rate, not obviously small. That figure is my own, from formulas the paper doesn't evaluate.

## Slips and inconsistencies I found
- The simulation rates on p. 69 don't follow from the stated parameters. The text says slow traders add at rate 1.82 and remove at rate 16.4. With δ = 0.3 and ν∘ − γ∘ = −4.999, the liquidity added per unit time is λ⁺_L δ^(ν∘−γ∘) ≈ 411 and removed λ⁻_L δ^(ν∘−γ∘) ≈ 3,699. Only my numbers fit the rest of the page. A queue of 3,699 draining at 3,288 a unit empties at 1.125, as the text says, while at 16.4 − 1.82 it would take about 254. The initial queue 100 × 0.3^(−2.999) = 3,699 checks out.
- The signs of the relative errors in Table 1 (p. 70) are inconsistent. Taking (theoretical − empirical)/theoretical, I get +3.08%, −0.71%, −12.33% and +1.53%. The table prints 3.08%, 0.71%, 12.34% and −1.53%, so two signs are flipped and the third value is off by 0.01 in rounding.
- Table 1's theoretical variances all imply σ̄² ≈ 1.6695 (13.043 / (40 × 12.5/64), and the same from the other three columns). From the Figure 2 caption values, γ > 1 and the definition of σ̄² on p. 66, I get (0.057/0.065)² + (0.0576/0.061)² = 1.6606. The gap is about 0.5%. I can't tell where it comes from; rounded σ values in the caption would be enough. It doesn't change the comparison.
- Lemma 7.5 (p. 73) has the corner cases swapped. For P* = (0, 1), p_B = 0, so the limit is min{0, V_A G_A} with mean −V_A/√(2π). The lemma prints −V_B/√(2π) there and −V_A/√(2π) for P* = (1, 0). The proof on p. 90 only computes −1/√(2π) and doesn't settle which V goes with which case. The general case formula is right.
- The limit law μ̌ before Corollary 7.3 (p. 72) is written min{p_B V_B G_A, p_A V_A G_A}, with G_A twice. Proposition C.1 and the proof of Corollary 7.2 (pp. 88 to 89) use G_B in the first slot, which is what independence of the two queues needs.
- The definition of κ̌ on p. 71 reads κ_A(δ, ε) + κ_B(δ, κ). The second argument should be ε.
- In the proof of Lemma A.1 (p. 74) the first line of the bound writes δ^(2ν∘−γ∘−2ι), which drops the δ² that comes from evaluating at time δ²T̂(1 + R). The next line, δ^(γ∘−2), is right with the δ² put back.
- The introduction dates the Flash Crash to May 6, 2011 (p. 59). It was May 6, 2010.
- Small things. Section 2 says "Sections 7" (p. 60). Equation (2) speaks of excess volatility, but Theorem 7.6 is about quadratic variation, so the correction is to the variance rate. The second citation of Moallemi and Sağlam (p. 62) ties their paper to an HFT premium in options, which isn't what their paper is about.

## What it means for my work (my own inference)
- It is not a test of the Moallemi and Sağlam closed form. It does cite Moallemi and Sağlam, as "The cost of latency", Oper. Res. to appear (p. 98), twice in passing (pp. 59, 62), and doesn't use their result. There is no latency in the model, no trader working an order, no cost and no data. My "no direct test found in my search" stands.
- On how a cost of delay scales with time and volatility, it says nothing directly. Its only square roots are the standard first passage spread of the queue's emptying time (Proposition 5.1) and the √(drain rate) in (2).
- The fast and slow scales are not latencies. ε is the relaxation time of the HFT order rates, and the condition ε ≪ δ² says HFT activity settles well within the time between price changes (Remark 4.2, p. 65). Nothing in the model is delayed.
- One thing does carry over, and I think it matters for 02. In this model the price is a pure jump process at the tick level and is diffusive only on scales much longer than the mean time between midpoint changes, δ²T̂. Moallemi and Sağlam treat the price as Brownian over the latency itself. So σ√Δt is a fair description only when Δt spans many midpoint changes. Below that, the price over the latency is mostly zero or one tick.
- Taking (49) at face value, the variance rate is tick² divided by the mean time between midpoint changes. In a one tick spread market, where Moallemi and Sağlam's spread δ equals this paper's tick, r = σ√Δt/δ then reduces to about √(Δt / mean time between midpoint changes). That is a rough reading that ignores the HFT term and the restart assumption, but it gives a cheap diagnostic. If my shortest delays are well below the mean gap between midpoint changes on a symbol, the closed form's Brownian premise is doubtful there before any other test.
- A notation clash to keep in mind when I write things up. This paper's δ is the tick, Moallemi and Sağlam's δ is the spread, and Menkveld and Zoican's δ is the exchange latency.
- The HFT volatility premium itself would feed into σ in r if it exists, but I measure σ from the data, so it is already in there. No modelling needed.
- No change to the 02 plan.

## Used in
02 literature check (no preregistration yet), as the model of tick level price dynamics and of when a diffusive price is a fair approximation.

## Open questions
- Has anyone tested Theorem 7.6, or the scaling in (2), on data? None found in my search so far.
- Where does the 0.5% gap in Table 1's σ̄² come from? I haven't compared the SSRN version's table.
- On my data, how does the mean time between midpoint changes compare with my delay grid, symbol by symbol? I haven't measured it. It would tell me where r means what the closed form assumes.
