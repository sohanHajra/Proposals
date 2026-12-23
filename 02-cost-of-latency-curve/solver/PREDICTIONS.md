# What the solver has to pass

Written 2026-12-23, US Central, before any solver code exists. The solver is the dynamic programme from the model check, moved out so 02 can call it for any σ, δ, μ, Δt and T. Every check below has its rule and its tolerance written here first. I'm trying to break it, not to show it works. Results go in [results/](results/), and claimcheck holds them to this file, so a later change here has to go under a Deviations heading.

If a tolerance turns out to be wrong, I don't change it here. I say so in the lab notebook with the date and the reason, and add a Deviations entry.

## What the solver does

For σ (price units per √second), δ (price), μ (buyers per second), Δt and T (seconds), it runs the Bellman equation (10) and (11) of Moallemi and Sağlam (2013, p. 1077) backwards and returns the Theorem 1 premia $u_i$, the value $h_0$ and the latency cost $\mathrm{LC} = 1 - h_0/\bar h_0$ with $\bar h_0 = \delta(1-e^{-\mu T})$ (Definition 1, p. 1078).

Slot counting: Section 3 (p. 1076) has $T = n\Delta t$ with $\ell_{n-1}$ a market order, so $h_{n-1} = 0$. That is the default. The other choice, which I call Figure 6, adds one slot, so the zero value sits at $t = T$ and the market order lands at $T + \Delta t$. This is the reading that reproduced their Figure 7 in the model check. $\bar h_0$ uses $T$ in both.

Closed form beside it: $r\sqrt{\log(1/(2\pi r^2))}$ with $r = \sigma\sqrt{\Delta t}/\delta$ (Corollary 1, p. 1078), and its slope in log Δt, $0.5 - 1/(2\log(1/(2\pi r^2)))$. Both are NaN when $r \ge 1/\sqrt{2\pi}$, where the log is not positive.

The search for each $u_i$ stays exactly as in the model check (a grid of 721 points on $[\delta - 15s, \delta + 3s]$, $s = \sigma\sqrt{\Delta t}$, then 80 golden section steps), so the model check numbers can't move. One thing is added. If the best grid point sits on either end of that range, the solver stops with an error instead of returning a price it never searched past.

## The dimensionless groups

Divide (10) by δ, writing $u = \delta\tilde u$, $h = \delta\tilde h$ and $s = r\delta$. The four Gaussian terms only see $u/s = \tilde u/r$ and $(u-\delta)/s = (\tilde u - 1)/r$, the buyer chance is $p = \mu\Delta t$, and the recursion runs $n = T/\Delta t$ steps from $\tilde h_{n-1} = 0$. $\bar h_0/\delta = 1 - e^{-pn}$. So LC depends on three numbers, $r$, $\mu\Delta t$ and $n$ (or $\mu T = n\mu\Delta t$), and on nothing else. The closed form only needs $r$ because it is the $\Delta t \to 0$ limit (p. 1078 to 1079). At a fixed T and a fixed delay, $n$ is fixed, so a table over $(r, \mu\Delta t)$ per delay is enough, and that is how the cache is keyed. A table over $(r, \mu\Delta t)$ alone, shared across delays, would be wrong.

## A. Reproducing the model check

- A1: Running the model check's own `dp` step with the moved code, into a scratch folder, writes a file identical byte for byte to model-check/results/dp.json once the `commit` field is set aside. That covers both countings at all 22 delays, the closed form and the last shading.
- A2: The solver's own LC equals the stored values within $10^{-12}$ relative: Section 3 counting 0.01873105707302157 at 1 ms and 0.24120036357340155 at 500 ms, Figure 6 counting 0.22595076572524228 at 500 ms, closed form 0.01951370851638706 and 0.21183767026537512.
- A3: The Section 3 premia from one run of $n+1$ slots equal, exactly, the premia from a run of $n$ slots, and the last shading $(\delta - u_{n-2})/s$ equals shading_last in dp.json exactly at every delay.

## B. Limits and shape

Goldman parameters below are the model check's: δ = 0.058, μ = 12.03 per minute, σ = 1.92 per day over a 23,400 s day, T = 10 s.

- B1, Δt to zero (Goldman, Δt = 500, 100, 10, 1, 0.1, 0.01 ms): LC strictly falls along the list under both countings. Corollary 1 says LC over the closed form goes to 1, so that ratio has to move toward 1 over 1, 0.1 and 0.01 ms. And at 0.01 ms the exact LC sits at or below the closed form.
- B2, monotone in Δt: At Goldman, LC does not fall over the delays that split 10 s into whole milliseconds from 1 to 500 ms, both countings, tolerance $10^{-12}$. In general I don't expect plain LC to be monotone. With σ at zero the model has a cost of its own, $\mathrm{LC}_0 = ((1-p)^{m} - e^{-\mu T})/(1-e^{-\mu T})$ with $m = n-1$ (Section 3) or $m = n$ (Figure 6). For Figure 6 it is negative and falls with Δt, which is Almgren's side point about using $\mu\Delta t$ as a chance. For Section 3 a first order expansion gives it a slope proportional to $1 - \mu T/2$, so it can fall with Δt once $\mu T > 2$. So the rule for random points is on the latency part. $\mathrm{LC} - \mathrm{LC}_0$ must not fall with Δt (tolerance $10^{-12}$) at Goldman and at 30 random points ($r$ at 1 ms log uniform on $[10^{-3}, 2]$, $\mu T$ log uniform on $[10^{-2}, 19]$ so $\mu\Delta t < 1$ at 500 ms, seed 20261223), both countings. I also report every place plain LC falls and check that $\mathrm{LC}_0$ falls over that same step.
- B3, monotone in σ: LC does not fall as $r$ rises over 60 log spaced values on $[10^{-4}, 50]$, at each of the six delays (n = 10000, 1000, 200, 100, 40, 20) and $\mu T$ = 0.01, 1, 2.005 and 10, both countings, tolerance $10^{-12}$.
- B4, σ to zero: At the same delays and $\mu T$, for $r$ = $10^{-2}$ down to $10^{-6}$ by factors of ten, $\mathrm{LC} - \mathrm{LC}_0$ is at least $-10^{-12}$, falls as $r$ falls, and for $r \le 10^{-3}$ is at most twice the closed form at that $r$.
- B5, μ: The model needs $\mu\Delta t < 1$, since $\mu\Delta t$ is the chance of a buyer in a slot (p. 1076). So at a fixed Δt, μ can't go to infinity inside the model, and the solver refuses $\mu\Delta t \ge 1$. Inside that range, three checks.
  - Corollary 1 says the leading term doesn't depend on μ or T. At n = 1000, the spread of $\mathrm{LC} - \mathrm{LC}_0$ across $\mu T$ = 0.01, 0.1, 1 and 10, as (max − min)/mean, gets smaller as $r$ goes $10^{-2}$, $10^{-4}$, $10^{-6}$.
  - Long horizon: at $r$ = 0.05 and $\mu\Delta t$ = 0.01, LC for n = 100, 1000 and 10000 settles, the second difference at least ten times smaller than the first.
  - Few buyers: at $r$ = 0.05 and n = 1000, LC for $\mu T$ = $10^{-2}$ down to $10^{-5}$ settles, each difference at most 0.2 of the one before, and stays between $\mathrm{LC}_0$ and 1.
- B6, scaling: Multiplying δ and σ by $a$ (0.001, 7.3, 10000) leaves LC unchanged, and so does multiplying Δt and T by $c$ (0.001, 0.37, 50) with μ divided by $c$ and σ by $\sqrt c$. Tolerance $10^{-12}$ absolute, at Goldman 100 ms and 4 random points, both countings. Solving with δ = 1 and Δt = 1 at the same $(r, \mu\Delta t, n)$ gives the same LC within $10^{-12}$. The attack the other way: scaling Δt, μ and σ by $c = 2$ at Goldman 100 ms while holding T fixed halves n, and LC has to change by more than $10^{-6}$. That shows $(r, \mu\Delta t)$ alone does not pin LC down.
- B7, bounds, 300 random points (seed 20261224, n from the six delays, $r$ log uniform on $[10^{-3}, 50]$, $\mu T$ log uniform on $[10^{-3}, \min(1000, n/2)]$): $0 \le \mathrm{LC}_{S3} - \mathrm{LC}_{F6} \le \mu\Delta t/(1 - e^{-\mu T}) + 10^{-12}$, because one more slot can only help and adds at most a chance $\mu\Delta t$ of a fill worth at most δ. $\mathrm{LC} \le 1$. Every premium is finite.
- B8, slopes: The closed form slope matches a central difference of log closed form in log Δt within $10^{-6}$ at five values of $r$ below 0.39. The dynamic programme's slope from 10 to 500 ms at Goldman is reported, with no rule.

## C. Numerical error

The model has no time grid of its own to refine, since Δt is a parameter. The numerical parts are the search for each $u_i$ and floating point.

- C1, the search: At Goldman's six delays and 30 random points with n up to 1000, rerun with the grid at 2x and 4x the points (1441, 2881), with the range twice as wide at 2x the points, and with 160 golden section steps. LC moves by at most $10^{-12}$ in every case.
- C2, rounding: The value of the solver's own policy recomputed in 40 digit arithmetic (mpmath) at Goldman's six delays differs from the double precision $h_0$ by at most $10^{-12}\delta$.
- The error budget is the largest of C1, C2 and the cache error in F1.

## D. Checks from outside the recursion

- D1, simulation: I simulate the trader of Section 3 with the solver's premia, prices at the slot ends and a buyer in each slot with chance $\mu\Delta t$, a million paths per point. Points: Goldman at 1, 100 and 500 ms (Section 3), Goldman at 500 ms (Figure 6), $(r, \mu\Delta t, n)$ = (1.0, 0.05, 20), (0.05, 0.4, 40), (0.2, 0.001, 1000) (Section 3) and the last one again (Figure 6). Two estimates each, the plain sale price and the sale price minus the bid when it sold, whose mean is the same because the bid is a martingale. Each must sit within three standard errors of the solver's LC, and the eight z scores of the second estimate together must give a chi square p of at least 0.01. Seeds from 20261223.
- D2, searching harder: At 200 random points with n in 20, 40, 100 and 200, and at every hundredth slot at Goldman 1 ms, a grid of 20,001 prices on $[\delta - 40s, \delta + 10s]$ in every slot never beats the solver's choice by more than $10^{-12}\delta$, and neither does a market order (value 0) or never filling (value $h_{i+1}$).
- D3, nudging the policy: At Goldman's six delays and 50 random points with n up to 1000, shifting every premium by ε·s with ε = ±0.01, ±0.1, ±0.5, ±2, or one premium at a time at five slots by ±0.1·s, and computing the policy's value exactly, never gives more than the solver's $h_0$ plus $10^{-12}\delta$.
- D4, a policy that reacts to the price: Theorem 1 says the best policy is a peg. I try $u_i + k X_i$, where $X_i$ is the last bid move, for k = −0.5 and 0.5, against the solver's peg on the same paths and buyers, a million paths at Goldman 500 ms and at (1.0, 0.05, 20). No such policy may beat the peg by more than three paired standard errors.

## E. Inputs and repeat runs

- E1: Each of these raises ValueError with the input named in the message: σ negative or zero, δ zero or negative, μ zero or negative, Δt zero or negative, Δt > T, T/Δt not a whole number, $\mu\Delta t \ge 1$, NaN or infinity in any input, a string, and a counting other than the two.
- E2: Running all checks twice gives identical results files apart from timings, which go in a file of their own. Inside one run, Goldman LC computed twice and one simulation rerun with the same seed agree exactly.
- E3: Closed form and its slope return NaN at and above $r = 1/\sqrt{2\pi}$ and a number below it.
- E4: With Δt = T there is nothing to do but sell at the bid, so Section 3 LC is exactly 1.

## F. The cache

The cache holds one table per delay and counting over $\log r$ on $[10^{-3}, 50]$ and $\log \mu T$ on $[10^{-3}, \min(1000, n/2)]$, for n = 10000, 1000, 200, 100, 40 and 20 at T = 10 s. It stores $G = (\mathrm{LC} - \mathrm{LC}_0)/r$, which stays of order one, and LC comes back as $\mathrm{LC}_0 + rG$. A bicubic spline joins the nodes. The grid density is set on a design sample with seed 1. F1 then runs once, on its own sample with seed 2.

- F1: 400 points, 100 on nodes, 100 at cell midpoints, 100 uniform over the domain and 100 within one cell of an edge including the corners, spread over the six delays and both countings. $|\mathrm{LC}_{\text{table}} - \mathrm{LC}_{\text{direct}}| \le \max(10^{-3}|\mathrm{LC}_{\text{direct}}|, 10^{-5})$ at every point.
- F2: A point outside the domain in $r$ or $\mu T$, a delay or horizon that isn't in the table, or an unknown counting raises ValueError. Points on the edge are answered.
- F3: The table carries a hash of the solver code. A table built from other code is refused when loaded.
- F4: Rebuilding the spline from every second and every fourth node, the worst F1 error shrinks as the grid gets finer.
- G, speed, reported with no rule: one direct solve for a cell (six delays, both countings), the same from the table, a sweep of 60 symbols by 15 days by 6 delays both ways, and the time to build the table.

## What I'll do if something fails

Report it, with the numbers, in the notebook. A failure in the solver gets fixed and every check rerun, with both runs reported. A failure that comes from the model itself, not the code, stays as a finding.

## Deviations

### 2026-12-23, the search for each premium, before any check ran

While setting the cache grid on its design sample, the solver stopped at $r$ = 50 with n = 1000, as this file said it would. The best premium there climbs past $\delta + 3s$ in the later slots, outside the model check's search range. Stopping would leave every large $r$ cell without an answer, so the solver now looks again in a window of the same width centred on that end point, up to 64 windows, and only stops after that. It also compares the best finite price with the two prices Section 3 allows outright (p. 1076), $\ell = +\infty$, never filling in that slot and worth $h_{i+1}$, and $\ell = -\infty$, a market order worth 0. A slot whose best grid point is inside the first window goes through exactly the same arithmetic as before, so A1 still applies unchanged. None of the checks above change.
