# A price that moves in ticks, spec and checks

Written 2026-12-27, US Central, before any code for this exists. On the three symbol days I have, the mean number of mid changes in a delay window is below one in 17 of 18 cells, and the changes come in jumps and bursts. Moallemi and Sağlam's bid is Brownian over the delay, so at short delays their LC may be the wrong yardstick for these books. This file sets out a second model to put beside it, the same programme with a bid that jumps, and the checks it has to pass. Results go in [results/tick_checks.json](results/tick_checks.json) and the build day numbers in [../results/tick/](../results/tick/). If a rule turns out to be wrong I leave it here and add a Deviations entry with the date and the reason.

## The model

Everything is as in the solver under rule A except the bid, and with it the value the trader could get without latency.

- The trader sells one unit within T = 10 s, deciding once per slot of length Δt, with Section 3's count of slots primary and Figure 6's beside it.
- A buyer turns up in a slot with chance $p = 1 - e^{-\mu\Delta t}$ and pays up to δ above the bid, where δ is the day's time weighted mean spread.
- The order priced at $u$ over the bid seen Δt earlier lands against a bid that has moved by X. If $u - X \le 0$ the order is at or through the bid and fills there. If $0 < u - X \le \delta$ it fills when a buyer turns up. Otherwise it waits for the next slot.
- The change. In the solver X is normal with standard deviation $\sigma\sqrt{\Delta t}$. Here the bid jumps at the times of a Poisson process with rate λ, each jump an integer number of steps h drawn from a law that is symmetric about zero, so over one slot X is h times a sum of a Poisson($\lambda\Delta t$) count of independent jumps. The plain case is plus or minus one step with equal chance. There is no Brownian part.
- Without latency the trader pegs at the bid plus δ and a jump of δ or more upward fills the order at the bid before the trader can move it. So the value without latency is $\bar h_0 = \frac{\delta\mu}{\mu + \lambda q}\left(1 - e^{-(\mu + \lambda q)T}\right)$, with q the chance that one jump is δ or more upward, and LC $= 1 - h_0/\bar h_0$. With q = 0 this is the solver's $\delta(1 - e^{-\mu T})$. Pegging lower than δ only adds crossings and lowers the premium, so δ is the best peg here.
- The trader's price $u$ can be any real number, as in the paper. It isn't rounded to the tick.

Between two consecutive points where some jump value $x$ satisfies $u = x$ or $u = x + \delta$, the value of a slot is linear and increasing in $u$, and at each such point it is continuous from the left. So the best $u$ in a slot is one of $kh$ or $kh + \delta$ for k in the support of X, or never filling, or a market order. The programme searches exactly that set, which makes it exact up to rounding and the truncation of the jump law below $10^{-15}$.

## λ and the jump size

λ is counted per symbol day from the same mid series and the same day that give σ. That is book_ticker for the BTCUSDT days, as in Step 0, and the book rebuilt from incremental_book_L2 for MEUSDT. λ is the number of changes of the mid inside [00:00, 24:00) UTC divided by 86,400 s. I also write down the size of each change in half ticks, the share of changes that go up, and how often a change has the same sign as the one before it. Those are description only.

What a jump is worth is the part the papers don't settle for these books, so the code carries three readings and computes all three.

- One tick: h is the exchange tick and every jump is one tick, up or down. This is the price in Kirilenko, Sowers and Meng's model.
- Same variance: plus or minus one step with $h = \sigma/\sqrt{\lambda}$, so that $\lambda h^2 = \sigma^2$. The bid has the solver's variance and only the shape of its path changes, mostly still and then a jump.
- Measured jumps: the day's own mid changes in half ticks, with up and down pooled so the law is symmetric, at rate λ. Its variance is $\lambda\,\mathrm{E}[J^2]$, the day's sum of squared mid changes per second.

Before writing this I looked at the mid changes on the three symbol days to see whether one tick is what they do. On MEUSDT most changes are half a tick and the root mean square is about 1.2 ticks. On BTCUSDT on 2026-10-01 the median change is 2.5 ticks and the root mean square about 13, and the sum of squared changes over the day is about a fifth of what the 1 minute σ says, because consecutive changes mostly share a sign. So on BTCUSDT a one tick bid moves far less than σ does, and the three readings will give very different numbers there. Which reading the preregistration takes as primary is still open. I haven't used any LC number to choose.

## Where the papers stand

From Moallemi and Sağlam. The whole programme, the slot structure, buyers who ignore the price and pay up to δ, a crossed order filling at the bid, and LC (Section 3, pp. 1076 to 1077, Definition 1 on p. 1078). They say the decomposition behind the programme only needs the bid to be a Markov martingale and name jump processes as an extension (p. 1074 and Section 4.4, p. 1080). Appendix D of the working paper does it for a Brownian bid with Gaussian jumps added (pp. 51 to 55). There the programme keeps its form (Theorem 4), the value without latency drops to $\frac{\delta\mu}{\mu + \lambda p}(1 - e^{-(\mu + \lambda p)T})$ with p the chance that a jump exceeds δ, because a jump can cross the order before the trader reacts ((D.5), p. 53), and LC is measured against that lower value. Its asymptotic LC is the Brownian one, so jumps add nothing to latency cost as Δt goes to zero, and only the diffusion part matters. For other jump laws they conjecture the same with p replaced by one minus the jump law at δ (p. 55). The $\bar h_0$ above is (D.5) with that conjecture's p.

From Kirilenko, Sowers and Meng. The price moves only in ticks, one tick each time a queue at the touch empties (Section 7, p. 71). Up and down moves are equally likely in the limit (Corollary 7.2, p. 72), and in the price behind Theorem 7.6 the signs are independent fair coins. Their variance rate is tick squared over the mean time between changes, to leading order (Theorem 7.6 and (49) to (50), p. 73), which is the same variance reading at $h$ equal to one tick.

My own choices. Taking out the Brownian part, so the bid only jumps. Moallemi and Sağlam keep it, citing tests that find a continuous part in stock prices, and with it gone their asymptotic LC is zero, so the tick model is only about finite delays. The jump laws, all on a lattice, where their Appendix D proves results for Gaussian jumps only. A Poisson count of jumps in each slot, where (D.2) allows at most one with chance λΔt, the same step that rule A takes for buyers. Gaps between jumps are then exponential. In Kirilenko, Sowers and Meng they are independent but follow the law of a race between two queues. λ counted on the mid to match σ, while the paper's reference price is the bid. Ties, an order exactly at the new bid, never happen under a continuous jump law and here they fill, so a jump of exactly δ counts in q. The same variance and measured jumps readings are mine. So is leaving the trader's price off the tick grid, which keeps the comparison with the solver to one change.

## Comparison with the replay

The tick model is a secondary, outside the Holm correction, and no verdict rests on it. In each arm, under the front rule, take the cells the mid change count flags, a mean below one change per window. For each flagged cell (a symbol at one delay, LC averaged over its test days) I compute $e_{MS} = |\mathrm{LC}_{meas} - \mathrm{LC}_{MS}|$ with the programme's LC from the tests, $e_{tick} = |\mathrm{LC}_{meas} - \mathrm{LC}_{tick}|$, and $d = e_{MS} - e_{tick}$. I report the median of d across flagged cells, with a 95% bootstrap interval that resamples whole symbols, 2,000 draws with seed 20261128, and the share of flagged cells where the tick model is closer. The tick model is called closer if the interval sits above zero, the Brownian model closer if it sits below, and neither otherwise. Beside it goes H1's slope with no intercept, measured LC on tick LC across the flagged cells, next to the same slope on Brownian LC over the same cells. The unflagged cells get the same numbers, reported beside. Cells with r at or above 0.40 count here, since neither model value needs the closed form.

Beside the tick model's own LC goes the value under tick dynamics of the premia the replay's trader actually uses, the Brownian ones, against the same $\bar h_0$, so that a gap between the two shows how much of any difference comes from the policy rather than the price.

## Checks

"Both countings" means Section 3 and Figure 6. Goldman means the model check's σ, δ and μ with T = 10 s. Brownian LC is the solver under rule A, `arrivals.solve(..., arrivals="poisson")`.

- K1, no jumps: with λ = 0 the tick LC equals the solver's LC with σ at zero under rule A, `arrivals.lc0(mu_dt, n, counting, "poisson")`, within $10^{-12}$, at Goldman μ and the six delays, both countings.
- K2, many small jumps: at Goldman σ, δ and μ and Δt of 100 and 500 ms, one step jumps with $h = \sigma/\sqrt{\lambda}$ and $\lambda\Delta t$ of 10, 100, 1,000 and 10,000. The gap to Brownian LC falls along that list under both countings and is below 0.002 at 10,000.
- K3, delay to zero: at four settings of (λ per second, $h/\delta$, μ per second) with one step jumps, (0.5, 0.8, 0.12), (0.5, 30, 3.8), (3.5, 0.8, 3.8) and (3.5, 30, 0.12), so q is zero in two and one half in two, LC under Section 3 falls strictly along Δt of 1, 0.1 and 0.01 ms and is below $10^{-3}$ at 0.01 ms. I report the slope of log LC on log Δt over those three delays without a pass rule, since a jump price should make it near 1 rather than near 1/2.
- K4, monotone in delay: on the grid λ in 0.5, 3.5 and 20 per second, $h/\delta$ in 0.1, 1 and 30, μ in 0.1 and 4 per second, LC under Section 3 doesn't fall from one delay to the next over 1, 10, 50, 100, 250 and 500 ms, allowing $10^{-9}$. A failure here would be a finding about the model, as B2 was, and gets reported with where it happens.
- K5, any μΔt: at μΔt of 0.5, $\ln 2$, 0.9, 0.99, 1, 1.01, 1.5 and 1.88 (Δt 500 ms, λ 3.5 per second, $h/\delta$ of 1), the programme returns a finite LC in [0, 1] under both countings, and LC changes by less than 0.01 between consecutive values from 0.99 to 1.01. There is no table here, so every cell is solved directly.
- K6, the candidate set: at 300 random slots (h, δ, λΔt, p and the next slot's value drawn at random), the best value over the candidate set is at least the best over a grid of 20,001 prices spanning the support, and the best over the grid with the candidates added never beats it by more than $10^{-12}$.
- K7, simulation: the trader follows the programme's premia against a simulated jump bid and simulated buyers, 400,000 paths at each of three points, Δt of 500 ms with one step jumps (λ 3.5, $h/\delta$ 1, μ 0.12), Δt of 100 ms with a law over 1 to 6 steps of h = δ/2 with weights in proportion to 1/k (λ 3.5, μ 3.8), and Δt of 500 ms with μΔt of 1.88. The mean sale price over the starting bid is within 3 standard errors of $h_0$ at each point, Figure 6 counting.
- K8, nothing old moves: msdp/core.py, msdp/arrivals.py and msdp/model.py are byte identical to the commit before this work, and every existing solver test still passes.

Seeds start at 20261227.

## What I'll do with the result

Put the tick model beside the Brownian LC on the three symbol days at the six delays as build day numbers, and add it to the preregistration draft as a secondary with the comparison above. A failure in the new code gets fixed and every check rerun, both runs reported. A failure that comes from the model stays as a finding.

## Deviations

### 2026-12-27, before the counted run

While building the code I ran a few of the settings above by hand to see that it worked. Wherever q is above zero, LC against $\bar h_0$ came out negative at the longer delays, about −0.5 at 250 and 500 ms with λ of 3.5 per second, μ of 0.1 and jumps of 30 spreads. That breaks K3, K4 and K5 as written, which all assume LC sits in [0, 1].

I think it comes from the slot model, not the code. The programme checks an order only once, against the net move of the bid between pricing and landing, and a buyer then meets it at that bid. While it rests nothing else can cross it. So an up jump followed by a down jump inside one slot never crosses the order, and a trader can even price one jump above the bid and wait for the bid to come up to it. $\bar h_0$ from (D.5) counts every jump of δ or more as a crossing. As Δt goes to zero the two agree, which is how (D.5) is derived, but with λΔt near 1 or above the slot model is simply worth more than trading without latency in continuous time. Moallemi and Sağlam's Lemma 2 bounds the same kind of gap at order Δt for a Brownian bid. Here it is of order λΔt and doesn't need small Δt to show.

K3, K4 and K5 stay as written and are reported as they come out. Beside them, written before the counted run, K9: on every K3, K4 and K5 setting the LC against $\delta(1 - e^{-\mu T})$, the value without latency inside the slot model, lies in [0, 1]; and on the settings where q is zero, K3 and K4 pass as written, and so does K5 rerun at $h/\delta$ of 0.8, since as written it has q of one half. Which of the two values without latency the tick model should be measured against, where jumps are larger than the spread, is a question for the preregistration and isn't settled here.

### 2026-12-27 evening, after the counted run, before the check on (D.5)

I picked (D.5) as the value without latency on condition that it survives one more check, and this is that check, written before any code for it. The question is whether the negative LC comes from the slot model rather than from (D.5).

Looking again at the counted results first, the negative cells on the build days are all in the same variance reading on BTCUSDT, where one jump is about 29 spreads. There LC is about −0.011 at 1 ms, −0.0011 at 0.1 ms and −0.0001 at 0.01 ms, so the slot model does tend to (D.5) as Δt goes to zero, from below and about in proportion to Δt. For most of the ten seconds the best premium is one jump plus δ, and δ only near the end. An up jump followed by a down jump inside one slot has a chance of order $(\lambda\Delta t)^2$, too small to make a gap in proportion to Δt, so my guess from the 2026-12-27 entry above may not be the whole story. A buyer and a jump in the same slot are both read against the bid at the slot's end, as if the buyer always came after the jump. That is my other guess. Neither is checked yet.

So the code gets three more slot models beside the one the counted run used, which I'll call net and which stays the default, so nothing already written changes.

- First passage. The order fills at the bid if the bid reaches it at any moment in the slot, not only at the end. Ties fill. A buyer then meets it at the bid at the slot's end, as before.
- One jump. At most one jump per slot, with chance $1 - e^{-\lambda\Delta t}$, the same step rule A takes for buyers and the step (D.2) takes with λΔt. Crossing against the net move, as in (D.3).
- Path. First passage, and buyers come at the times of a Poisson process with rate μ inside the slot and meet the order at the bid of that moment. A trader with no latency can copy any slot policy of this model by leaving the same price in the book for the slot, which is why I expect it to sit below (D.5). That expectation is not a result.

All three are computed exactly on the lattice, by stepping back over the number of jumps (and buyers, for the path model) with the Poisson count cut where its tail falls below $10^{-16}$. The candidate set is the same, kh and kh + δ, since the value of a slot still only changes form where u is a jump value or a jump value plus δ.

What counts as (D.5) holding up, fixed now. With the first passage model, on the three symbol days under all three jump readings at the six delays and both countings, and on every K3, K4 and K5 setting, LC against $\bar h_0$ lies in [0, 1] to within $10^{-9}$. On the symbol days LC under Section 3 falls in size over 1, 0.1 and 0.01 ms and is below $10^{-3}$ at 0.01 ms, and K3 passes as written. If the first passage model does all of that, (D.5) is the yardstick and the first passage check is the tick model's main version, with net reported beside it. If it fails and the path model passes, (D.5) only holds up with buyers timed inside the slot too, which changes rule A as well, so that is a separate choice and nothing in the preregistration draft changes. If both fail, nothing changes there either. The one jump and net models are reported with no pass rule. Results go to [results/tick_slot_models.json](results/tick_slot_models.json), new tests to tests/test_tick_slots.py, and results/tick_checks.json stays as it is.

### 2026-12-28, before changing the runner

After the check above I settled on the path slot model as the tick model's main version, with (D.5) as the value without latency, and the net slot model reported in full beside it with the same statistics (notebook, 2026-12-27 late). The code still had net as its default, so this note comes before that changes.

- The runner, replay/tick_inputs.py, now runs path by default and can run net, or both side by side. tick.solve in the solver keeps net as its default, so the checks above and their results files reproduce as they are.
- results/tick stays as it is. The three symbol days are rerun into results/tick_v2 under both slot models, all three jump readings, the same six delays and both countings.
- The 60 drawn symbols on both build days get the tick LC under path and net with the day's own mid changes as the jump law, read from results/build_inputs_v4, into results/tick_draw. What gets reported is fixed now and has no pass rule. For each slot model, the number of cells with LC below −1e-9 over symbol days, delays and countings, and the median across symbols of the Section 3 LC at 1 and 500 ms, per day and over both days, for the tick optimal LC and for the Brownian premia valued on the jumping bid.
