# Recovery test

Written 2026-12-28, before the engine is finished and before any recovery run. The question is whether the replay engine, run on books simulated from Moallemi and Sağlam's own Section 3 model, gives back the dynamic programme's LC. If it can't do that where the model is true, nothing it says about real books means much.

## The simulated books

Each episode gets its own book, and each delay its own set of episodes, because the model's bid only moves at slot ends.

- Prices sit on a tick of δ/1000, so rounding a limit down costs at most a thousandth of the spread.
- The bid starts at 1000δ and moves at t0 + kΔt, k = 1, 2, ..., by a normal step with variance σ²Δt rounded to the tick. Nothing else moves it.
- The ask is always the bid plus δ. The bid shows 10⁶ units and the ask shows 1, so selling one unit into the bids always fills at the best bid, as the model's trader does when crossed.
- Buyers arrive as a Poisson process at rate μ. Each one is a buy trade at the ask of size 2, so it fills a resting order at or below the ask under every queue rule. A slot then holds a buyer with chance 1 − e^(−μΔt), which is rule A.
- One unit to sell, T = 10 s, the six delays 1, 10, 50, 100, 250 and 500 ms.

## The points

- Goldman, from the model check, with δ = 0.058, μ = 12.03 per minute and σ = 1.92 over a 23,400 s day, so r at 100 ms is about 0.068.
- Three more on the r grid, with Goldman's δ and μ and σ set so that r at 100 ms is 0.03, 0.15 and 0.35.
- One more, reported with no pass rule. r at 100 ms of 0.15 with μ = 3.77 per second, about BTCUSDT on 2026-10-01, where μΔt is close to 1 at 250 ms and above it at 500 ms.

20,000 episodes for each point and delay, seeds from 20261228. The model LC is solver/msdp/arrivals.solve with arrivals="poisson" and the same σ, δ, μ, Δt and T.

## What is measured

On each set of episodes, measured LC = 1 − mean(V(Δt) − V(cross)) / mean(V(0) − V(cross)), with all three traders on the same books, under front and walk the book, Section 3 counting. Its standard error is a bootstrap over episodes, 500 draws with seed 20261128, the same as the noise floor. z = (measured LC − model LC) / that error.

## Pass rule

As the draft states it, the engine passes if |z| ≤ 2 at every delay at all four points.

That rule has a problem I only saw while writing this. It makes 24 comparisons on independent books, and if the engine were exactly right each one would still land outside 2 errors about one time in twenty, so all 24 inside has a chance of about 0.95²⁴ ≈ 0.29. A correct engine would fail it about seven times in ten. The solver's simulation test (D1 in solver/PREDICTIONS.md) handled the same thing with 3 errors per cell and a chi square on all the z scores together. My proposal is the same here. Every |z| ≤ 3 and the 24 z² together give a chi square p of at least 0.01, with the draft's 2 error count reported beside it. Decided 2026-12-28, before any recovery run. The engine passes if every |z| ≤ 3 and the 24 z² give a chi square p of at least 0.01 on 24 degrees of freedom. The count of cells with |z| > 2 is reported beside it. A correct engine trips the per cell part about 6% of the time (1 − 0.9973²⁴).

## Reported beside it, no pass rule

- The fifth point.
- Mean V(0) against the value without latency, δ(1 − e^(−μT)), as a z score.
- Fill at limit, random and back, and the Figure 6 counting against the programme's Figure 6 LC.

## If it fails

The engine is looked at and fixed before the lock, every run is reported, and the rule above doesn't move.

## A check on real build days that goes with it

The book drops level updates priced outside its array, a fifth to five times the first median price (621,051 on BTCUSDT 2026-10-01, about 1.7 million a day on BNBUSDT). For every drawn symbol's build days I'll record, for each dropped update, its distance from the touch at that moment. It passes if none is within half the touch price, since an update that close could matter to the queue or to walking the book.
