# Recovery test

Written 2026-12-28, before any recovery run. Run on books simulated from Moallemi and Sağlam's own Section 3 model, the engine should give back the dynamic programme's LC. If it can't where the model is true, its real book results mean little.

## The simulated books

One book per episode and a fresh set of episodes per delay, since the model's bid only moves at slot ends.

- Tick δ/1000, so rounding a limit costs at most a thousandth of the spread.
- The bid starts at 1000δ and moves only at t0 + kΔt, by a normal step with variance σ²Δt rounded to the tick.
- The ask is the bid plus δ. The bid shows 10⁶ units and the ask 1, so a crossed unit always fills at the best bid.
- Buyers are a Poisson process at rate μ, each a buy trade of size 2 at the ask, so one fills a resting order under every queue rule. A slot holds a buyer with chance 1 − e^(−μΔt) (rule A).
- One unit, T = 10 s, delays 1, 10, 50, 100, 250 and 500 ms.

## The points

- Goldman, from the model check, with δ = 0.058, μ = 12.03 a minute, σ = 1.92 over a 23,400 s day (r at 100 ms about 0.068).
- Goldman's δ and μ with σ set so r at 100 ms is 0.03, 0.15 and 0.35.
- Reported with no pass rule, r of 0.15 with μ = 3.77 a second, about BTCUSDT on 2026-10-01, where μΔt nears 1 at 250 ms and passes it at 500 ms.

20,000 episodes per point and delay, seeds from 20261228. Model LC from solver/msdp/arrivals.solve with arrivals="poisson" and the same inputs.

## What is measured

Measured LC = 1 − mean(V(Δt) − V(cross)) / mean(V(0) − V(cross)), all three traders on the same books, front queue, walk the book, Section 3 counting. Standard error by bootstrap over episodes, 500 draws, seed 20261128. z = (measured − model) / error.

## Pass rule

Decided 2026-12-28, before any run. Every |z| ≤ 3 over the 24 cells (four points, six delays), and the 24 z² give a chi square p of at least 0.01 on 24 degrees of freedom. The count of cells with |z| > 2 is reported beside it.

The draft's |z| ≤ 2 in every cell was dropped because a correct engine would pass that only about 0.95²⁴ ≈ 29% of the time. The new rule follows the solver's simulation test (D1 in solver/PREDICTIONS.md); a correct engine trips its per cell part about 6% of the time (1 − 0.9973²⁴).

## Reported beside it, no pass rule

- The fifth point.
- Mean V(0) against δ(1 − e^(−μT)), as a z score.
- Fill at limit, random and back queues, and Figure 6 counting against the programme's Figure 6 LC.

## If it fails

The engine is fixed before the lock, every run is reported, and the rule doesn't move.

## Check on real build days

The book drops level updates priced outside its array, a fifth to five times the first median price (621,051 on BTCUSDT 2026-10-01, about 1.7 million a day on BNBUSDT). For every drawn symbol's build days I'll record each dropped update's distance from the touch. It passes if none is within half the touch price, since one that close could matter to the queue or the walk.
