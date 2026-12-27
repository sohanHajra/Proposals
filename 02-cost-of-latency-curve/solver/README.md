# Solver

Moallemi and Sağlam's dynamic programme for any σ, δ, μ, Δt and T. It used to live inside the [model check](../model-check/README.md), and I moved it here so the rest of 02 can call it. It gives the Theorem 1 premia, the value $h_0$ and LC under both ways of counting slots, the closed form and its slope beside them, and a cache for sweeps over many symbol days.

Every check it had to pass is in [PREDICTIONS.md](PREDICTIONS.md), written before any of this code. The results are in [results/checks.json](results/checks.json).

## Using it

```python
from msdp import core, table

sol = core.solve(sigma, delta, mu, dt, T)      # sigma per sqrt second, delta in price, mu per second, dt and T in seconds
sol.lc["section3"], sol.lc["figure6"]         # LC under each slot counting
sol.premia["section3"]                        # Theorem 1 premia over the bid; the last decision is a market order
core.closed_form_lc(sol.r), core.closed_form_slope(sol.r)

tab = table.Table("results/table/lc_table")
tab.lc(sigmas, deltas, mus, dt, T, "section3")  # arrays at one delay; anything outside the table is refused
```

Bad inputs raise ValueError and name the input. That includes $\mu\Delta t \ge 1$, since the model uses $\mu\Delta t$ as the chance of a buyer in a slot and needs $\Delta t < 1/\mu$ (p. 1076).

The chance of a buyer in a slot can also be set by hand, through `msdp.arrivals`.

```python
from msdp import arrivals
sol = arrivals.solve(sigma, delta, mu, dt, T, arrivals="poisson")   # 1 - exp(-mu dt) per slot, any mu dt
arrivals.lc_from_table(tab, r, mu_dt, n, "section3")                 # the same from the cache, while 1 - exp(-mu dt) fits in it
```

`"per_slot"` is the default and returns what `core.solve` does. `"per_slot_below_1"` switches to the Poisson chance only from 1<!--nc--> on. The simulator takes `arrivals="poisson"` too, and then draws arrival times instead of one coin per slot.

The replay asks for model LC through `msdp.model`, a whole array of symbol days at one delay.

```python
from msdp import model
lc, how = model.model_lc(sigmas, deltas, mus, dt, T, tab=tab)                 # rule A, Section 3 counting
lc, how = model.model_lc(sigmas, deltas, mus, dt, T, rule="mu_dt", tab=tab)   # the Section 3 chance, NaN where mu dt >= 1
```

Rule A is the chance $1 - e^{-\mu\Delta t}$ in every slot, the primary rule in 02. The table only reaches a chance of 1/2<!--nc--> per slot, so it serves rule A up to $\mu\Delta t$ of about $\ln 2$, and cells above that, or off the grid, are solved directly. `how` says which way each cell went, and `"outside"` marks the cells the $\mu\Delta t$ rule can't take, so they can be counted.

## A bid that moves in ticks

`msdp.tick` is the same programme with a bid that only jumps, at rate λ, by whole steps from any symmetric law, with buyers under rule A. Without latency a jump of δ or more upward fills a pegged order at the bid, so LC is measured against Moallemi and Sağlam's value for that case, (D.5) in Appendix D of the working paper. The best premium in a slot always sits at a jump value or a jump value plus δ, so the search over that set is exact. The spec, what comes from the papers and what is my own choice, and the checks are in [PREDICTIONS_tick.md](PREDICTIONS_tick.md), written before the code, and the results in [results/tick_checks.json](results/tick_checks.json). Three other ways of reading a slot sit beside the default, net. In one the bid can reach the order at any moment in the slot, in one a slot has at most one jump, and in one buyers are timed inside the slot as well. Why they're there is in the Deviations of the spec, and what they give is in [results/tick_slot_models.json](results/tick_slot_models.json).

```python
from msdp import tick
sol = tick.solve(h, delta, mu, lam, dt, T)             # one step jumps of size h
sol = tick.solve(h, delta, mu, lam, dt, T, {1: 5, 2: 3}) # any law on whole steps, mirrored
sol = tick.solve(h, delta, mu, lam, dt, T, slots="path")  # net (default), first_passage, one_jump, path
sol.lc["section3"], sol.lc_plain["section3"]           # against (D.5), and against delta (1 - exp(-mu T))
tick.brownian_policy_lc(sigma, h, delta, mu, lam, dt, T)  # the Brownian premia, valued under the jumps
```

Six of the nine checks pass. The three that fail assume LC stays between 0<!--nc--> and 1<!--nc-->, and wherever a jump can reach δ the slot model is worth more than (D.5) at longer delays, because it only checks an order against the net move when it lands. Against the value inside the slot model LC stays in range. The lab notebook entry of 2026-12-27 has the details and the build day numbers.

## What LC depends on

Divide equation (10) by δ and everything left is $r = \sigma\sqrt{\Delta t}/\delta$, the buyer chance $\mu\Delta t$ and the number of slots $n = T/\Delta t$. The steps are in [PREDICTIONS.md](PREDICTIONS.md#the-dimensionless-groups). The closed form only needs $r$ because it is the $\Delta t \to 0$ limit (Corollary 1, p. 1078). So at a fixed T and a fixed delay the cache can be a table over $r$ and $\mu\Delta t$, one per delay. One table shared across delays would be wrong. Holding T fixed while rescaling Δt, μ and σ together changes LC by 0.022<!--c:sol.b6.held--> at the Goldman parameters and 100<!--nc--> ms, even though $r$ and $\mu\Delta t$ stay put.

## Two ways to count slots

Section 3 has $T = n\Delta t$, with the market order decided at $T - \Delta t$, so it lands at $T$. That is the default and the primary count in 02. The other count adds one slot, so the market order lands at $T + \Delta t$. It is the reading that reproduced their Figure 7 in the model check. Both come from one run, since the Section 3 problem is the second step of the longer one.

## What the checks found

All but two pass.

- The model check comes back exactly. Its own step for the dynamic programme, run with the moved code, writes a dp.json identical byte for byte to the stored one, all 88<!--c:sol.a1.n--> values.
- A simulation of the trader using the solver's premia sits within 1.63<!--c:sol.d1.maxz--> standard errors of the solver at all eight points, with p = 0.84<!--c:sol.d1.p--> for the eight together.
- Searching each slot on a much finer grid, nudging the premia, or letting the price react to the last move never beats the solver. The reacting policies come out worse.
- Refining the search and redoing the value in 40<!--nc--> digit arithmetic only moves LC in the last digits of a double. The cache is the largest error, at most 0.14<!--c:sol.f1.worst--> of what I allowed it. With every second node only, it would miss by 8.2<!--c:sol.f4.half--> times the allowance.
- LC isn't monotone in Δt everywhere. Net of what it costs with σ at zero, it falls with Δt at 13<!--c:sol.fu.latpoints--> of the 31<!--nc--> points I tried, but only where $r$ is above 1.1<!--c:sol.fu.latmin-->, where the closed form doesn't exist. LC itself only falls where $r$ is above 2.5<!--c:sol.fu.lcmin-->, and by at most 0.001<!--c:sol.fu.lcfall-->. At the Goldman parameters it never falls.
- Over long horizons LC keeps drifting down instead of settling. With $r$ = 0.05<!--nc--> and $\mu\Delta t$ = 0.01<!--nc--> it goes 0.115<!--c:sol.b5.n100-->, 0.039<!--c:sol.b5.n1000--> and 0.020<!--c:sol.b5.n10000--> as $\mu T$ goes 1<!--nc-->, 10<!--nc--> and 100<!--nc-->. I had expected it to settle much faster.

A simulation agrees with the solver at five of the points behind those last two ([results/followup.json](results/followup.json)), so I read both as how the model behaves, not as bugs.

## Speed

On two shared cores, so read these as rough. Solving one symbol day directly at the six delays, both countings, takes 0.27<!--c:sol.g.cell--> s, and a sweep of 60<!--nc--> symbols by 15<!--nc--> days by 6<!--nc--> delays would take about 277<!--c:sol.g.sweep--> s (timed on one day of 60<!--nc--> symbols and multiplied by 15<!--nc-->). From the table the same sweep takes 2.6<!--c:sol.g.tab--> ms. Building the table costs about 2,131<!--c:sol.g.build--> CPU seconds, nearly all of it the 1<!--nc--> ms table.

## Limits

- The solver is exact for the model, nothing more. A Brownian bid, a fixed spread, buyers who ignore prices and one trader. That is the model being tested, so it can't be fixed here. The tick model above swaps the Brownian bid for one that jumps.
- The table covers $r$ from 0.001<!--nc--> to 50<!--nc--> and $\mu T$ from 0.001<!--nc--> to 1,000<!--nc--> or $n/2$, whichever is smaller, at the six delays of the draft. Anything else needs a direct solve, which `msdp.model` does on its own.
- Cells with $\mu\Delta t \ge 1$ are outside the model as written and `core.solve` refuses them. Fixed for 02 by rule A, $1 - e^{-\mu\Delta t}$ per slot (c10e5bc), which a simulation with buyers arriving in continuous time agrees with ([checks](PREDICTIONS_fill_chance.md), [results](results/fill_chance.json)). That rule raises Goldman's LC at 500<!--nc--> ms by 0.016<!--c:fc.g500.gap-->, about 6.6%<!--c:fc.g500.rel--> of it, and the change shrinks like Δt, so the closed form doesn't move.
- I don't have a worked explanation for either failing check yet, only the simulation showing the solver is right about its model there. I'll try one before the lock, 2027-01-10 to 01-13.
- The tick model's jump law is the day's own mid changes, with one tick and same variance beside it. The value it's measured against is still open. (D.5) only stays inside [0<!--nc-->, 1<!--nc-->] when buyers are timed inside the slot too, which changes rule A for the tick model. Decided before the preregistration, by 2027-01-13.

## Rerunning

`make env` sets up the pinned packages in requirements.txt. `make test` runs the unit tests, `make table` builds the cache, `make checks` runs every check and writes results/checks.json and results/perf.json (it exits with an error, since two checks fail), `make followup` redoes the follow up, `make fill_chance` runs the buyer chance checks once and writes results/fill_chance.json, `make tick` runs the tick model checks once and writes results/tick_checks.json, and `make tick_slots` runs the check on (D.5) with the four slot models and writes results/tick_slot_models.json. `make repeat` clears the check cache, runs every check a second time on the same table and compares the two results files. Everything is seeded.
