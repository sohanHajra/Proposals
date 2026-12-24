# The buyer chance per slot, checks

Written 2026-12-23, US Central, before any code for this exists. The solver uses $\mu\Delta t$ as the chance that a buyer arrives in a slot, as Section 3 does (p. 1076), so it refuses $\mu\Delta t \ge 1$. Busy symbols at 250 and 500 ms may land there, and 02 needs a rule for those cells before the preregistration. These are the checks that decide it, with their rules written first. Results go in [results/fill_chance.json](results/fill_chance.json). If a rule turns out to be wrong I leave it here and add a Deviations entry with the date and the reason.

## The three options

- A: $p = 1 - e^{-\mu\Delta t}$ in every slot. That is the chance of at least one arrival in a slot when buyers arrive as a Poisson process at rate μ, as in Section 2 (p. 1074).
- B: $p = \mu\Delta t$ below 1 and $1 - e^{-\mu\Delta t}$ at or above 1.
- C: keep $p = \mu\Delta t$ and drop every cell with $\mu\Delta t \ge 1$. This is what the solver does now.

"The current rule" below means $p = \mu\Delta t$, the solver as it stands.

Everything else stays as it is. $\bar h_0 = \delta(1 - e^{-\mu T})$ is the same under every option (Definition 1, p. 1078), the bid is the same, and a buyer who arrives in a slot fills the order on the same terms. Only the chance of a buyer in a slot changes, and since the order is one share a second buyer in the same slot changes nothing.

## Where the code goes

The new rule is an explicit argument, never a new default. It sits in a module of its own, msdp/arrivals.py, which calls the dynamic programme in msdp/core.py with the chance it wants. core.py itself stays as committed, because the cache carries a hash of that file and refuses to load when it changes (F3 in [PREDICTIONS.md](PREDICTIONS.md)). The simulator gets an argument for how buyers arrive, with the per slot draw as the default.

## Checks

Seeds start at 20261224. "Both countings" means Section 3 and Figure 6 as in [PREDICTIONS.md](PREDICTIONS.md). Goldman means the model check's parameters, δ = 0.058, μ = 12.03 per minute, σ = 1.92 per day over 23,400 s, T = 10 s.

- P1, the paper's words: I quote the paper's own words on how buyers arrive, with pages, from Section 2, Section 3 and its endnote, and Section 4.3. No pass rule. The quotes go in the results file and the notebook.
- P2, no buyer: At 1,000 random points, n drawn from 20, 40, 100, 200, 1000 and 10000 and $\mu\Delta t$ log uniform on $[10^{-4}, 5]$, A gives $(1-p)^n = e^{-\mu T}$ within $10^{-12}$ relative, and the value of Lemma 2's discrete model without latency, $\delta(1 - (1-p)^n)$ (p. 1079), equals $\bar h_0$ within $10^{-12}$ relative. Under the current rule, at the points with $\mu\Delta t < 1$, $(1-\mu\Delta t)^n$ is strictly below $e^{-\mu T}$ everywhere, and I report the largest relative gap. Then in the dynamic programme itself, at 30 random points with $r = 10^{-7}$, A's LC under Figure 6 counting is within $10^{-5}$ of 0, and under Section 3 counting within $10^{-5}$ of $e^{-\mu T}(e^{\mu\Delta t} - 1)/(1 - e^{-\mu T})$. Section 3 has only n − 1 slots in which a buyer can meet the order, since nothing is in the book during the first one, so its chance of no buyer is $e^{-\mu(T - \Delta t)}$. That part is latency and has nothing to do with the arrival rule.
- P3, simulation:
  - P3a: Buyers arrive in continuous time with exponential gaps at rate μ, and a slot has a buyer when it holds at least one arrival. The trader uses A's premia. A million paths per point at Goldman 500 ms (both countings), and at $(r, \mu\Delta t, n)$ = (0.2, 0.8, 20), (0.2, 1.5, 20), (1.0, 3.0, 40), (0.05, 0.5, 40) under Section 3 and (0.1, 1.2, 40) under Figure 6. Each z score, both estimates as in D1, is within 3 of A's LC, and the seven second estimate z scores together give a chi square p of at least 0.01.
  - P3b: A buyer in each slot with chance $\mu\Delta t$, the current premia, against the current LC, at Goldman 500 ms (Section 3), (0.2, 0.8, 20) and (0.05, 0.5, 40) under Section 3 and (0.1, 0.95, 40) under Figure 6. Same rule.
  - P3c: Poisson buyers as in P3a but with the current premia, against the current LC, at Goldman 500 ms and at (0.2, 0.8, 20), both Section 3. I expect the current LC to miss the simulation by more than 3 standard errors at (0.2, 0.8, 20). At Goldman I make no call and report the z score.
  - P3d: With the per slot draw as the default, the edited simulator gives exactly the stored D1 numbers for Goldman 500 ms, Section 3 (same seeds, ten batches of 100,000), every field equal.
- P4, size of the change
  - P4a: At Goldman, at all 22 model check delays and both countings, I report $\mathrm{LC}_A - \mathrm{LC}$ and that over LC. The rule is that the gap is positive at every delay and grows with Δt.
  - P4b: Over $r$ in 0.01, 0.05, 0.1, 0.2, 0.4, 1, 2 and 5, $\mu\Delta t$ in 0.01, 0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 0.9 and 0.99, and n in 20, 40 and 100 (500, 250 and 100 ms at T = 10 s), both countings, I report the gap and its largest value per n. The rule is that it is positive at every point. I also report A's LC at $\mu\Delta t$ of 1, 1.5, 2, 3 and 5 on the same $r$ and n, where the current rule has no answer.
- P5, B's jump: At the P4b values of $r$ and n, both countings, B's LC at $\mu\Delta t = 1 - 10^{-9}$ and at 1. The rule is that the jump is larger than $10^{-6}$ and larger than 1,000 times the change between $1 - 2\cdot10^{-9}$ and $1 - 10^{-9}$, at every point. A at the same three values changes by at most $10^{-6}$ across 1.
- P6, Δt to zero: At Goldman with Δt = 500, 100, 10, 1, 0.1 and 0.01 ms, both countings. The rules are that $|\mathrm{LC}_A - \mathrm{LC}|$ strictly falls along the list, and so does $|\mathrm{LC}_A - \mathrm{LC}|/\mathrm{LC}$. The slope of log of the gap on log Δt over 1, 0.1 and 0.01 ms is between 0.8 and 1.2, so the gap is of order Δt while LC is of order $\sqrt{\Delta t \log(1/\Delta t)}$. A's LC over the closed form moves toward 1 over 1, 0.1 and 0.01 ms, as B1 asks of the current rule.
- P7, nothing old moves
  - P7a: msdp/core.py is byte identical to the copy at the commit before this work.
  - P7b: The model check's own dp step, run into a scratch folder, writes a dp.json identical to the stored one once the commit field is set aside, as in A1.
  - P7c: The sha256 of every file under solver/results/ and model-check/results/, of every PREDICTIONS.md and of every PREREGISTRATION.md in the repo is the same before and after the run, and the cache still loads and answers.
  - P7d: Called without the new argument, arrivals.solve returns exactly what core.solve returns, at Goldman's six delays, both countings.
- P8, cache under A: Because the dynamic programme only sees p, A's LC can be read off the existing table at $\mu\Delta t' = p$ and rescaled, $\mathrm{LC}_A = 1 - (1 - \mathrm{LC})(1 - e^{-pn})/(1 - (1-p)^n)$. That needs $pn$ inside the table, so $\mu\Delta t$ up to $\log 2$ at most. At 200 random points (n from the six delays, $r$ log uniform on $[10^{-3}, 50]$, $pn$ log uniform inside the table), the table's answer is within $\max(10^{-3}|\mathrm{LC}_A|, 10^{-5})$ of a direct solve, the same allowance as F1.

## What I'll do with the result

Recommend one of A, B or C for the preregistration draft, with the numbers. The draft itself isn't touched here. A failure in the new code gets fixed and every check rerun, both runs reported. A failure that comes from the model stays as a finding.

## Deviations

### 2026-12-23, P2 after the run

P2 failed on its first part. Under A the chance of no buyer, $(1-p)^n$ against $e^{-\mu T}$, missed by up to $1.5\cdot10^{-11}$ relative, above the $10^{-12}$ I allowed. Everything else in P2 passed. My guess is rounding. When $\mu\Delta t$ is large, $1 - p = e^{-\mu\Delta t}$ is small and a double holds it with a relative error near $2^{-53}e^{\mu\Delta t}$, and n slots add that up. The tolerance didn't allow for it. P2 stays a fail as written. To tell rounding from a wrong identity I run one follow up on the same 1,000 points, with its rule set here first. At every point that missed $10^{-12}$, the identity has to hold within $10^{-40}$ in 50 digit arithmetic, and the double error has to sit below $4n\,2^{-53}(e^{\mu\Delta t} + \mu\Delta t)$. If both hold, the miss is rounding in the check. If either fails, it's a real problem and I say so.
