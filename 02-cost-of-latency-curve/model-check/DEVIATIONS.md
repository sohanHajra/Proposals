# Deviations from the predictions file

PREDICTIONS.md stays exactly as committed on 2026-12-02. Anything I change after that is written here, dated, before the affected arm is run.

## 2026-12-04, D1 limit price

A second reader pointed out that the D1 limit as written, $S(T_i) - c\thinspace \sigma\sqrt{\Delta t}$, doesn't say what $S$ is. In Moallemi and Sağlam $S_t$ is the best bid (Section 2). A sell limit shaded below the bid would cross the moment it's placed, so the line can't mean what it literally says.

I keep $S$ as the bid, as in the paper, and add the missing spread. D1 now sets

$$L_i = S(T_i) + \delta - c\thinspace \sigma\sqrt{\Delta t}$$

and holds it over $[T_i, T_{i+1})$. This is the paper's own shape for a safety margin. Section 4.2 writes the shaded limit as $\ell'_0 = S_0 + \delta - C\sigma\sqrt{\Delta t}$, shaded down from the continuous peg $L_t = S_t + \delta$ of Lemma 1. The only change from what I meant on 2026-12-02 is writing the $\delta$ down.

Fill rules for D1, both taken from Section 2.1 of the paper.

- A buyer arriving at $\tau$ fills the order if $L_i \le S_\tau + \delta$, using the bid at the moment of arrival.
- The order also fills if the bid reaches the limit, $S_\tau \ge L_i$. With $c\thinspace \sigma\sqrt{\Delta t} \ge \delta$ that happens at once, which is a market order.

Nothing else in PREDICTIONS.md changes. The predictions P1 to P4, the grid for $c$, the parameters and the judging rule are as written. No D1 code had been run when this was written.

One note on symbols. The paper calls the buyer arrival rate $\mu$. PREDICTIONS.md uses $\lambda$, as Almgren does. They're the same quantity.

## 2026-12-04, details PREDICTIONS.md left open

Written before any simulation was run. Nothing here changes a prediction. These fill in what the file didn't pin down. The code is in [sim/](sim/) and every setting is in [sim/config.json](sim/config.json).

- Parameters: $\delta = 0.058$, $\mu = 12.03$ per minute, $T = 10$ s. The paper gives $\sigma = 1.92$ per day, and I turn that into per second with a 6.5 hour session, which reproduces their 17.9% a year with 252 days.
- $\Delta t$: 0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50, 100, 200 and 500 ms. The three smallest are 0.05, 0.1 and 0.2 ms.
- Paths: a million per $\Delta t$, in ten batches with their own seeds, base seed 20261204.
- L: Section 3 as written, $T = n\Delta t$ with $\ell_{n-1}$ a market order, prices from the exact dynamic program (10) and (11), a buyer in each slot with chance $\mu\Delta t$.
- D0: the Lemma 2 policy, $S(T_i) + \delta$.
- D1: one $c$ for the whole 10 s, from 0 to 6 in steps of 0.25. I pick $c$ on 200,000 separate paths and report the cost on the million, so the choice doesn't flatter the cost. Inside an interval the bid is checked for touching the limit with the exact chance for a Brownian path between the points I simulate.
- Buyers: the slots with chance $\mu\Delta t$ are built from the same Poisson buyers as every other arm, plus a few extra slots, so the arms still share their buyers.
- Cost: C's payoff minus the arm's, path by path, divided by $\bar h_0 = \delta(1 - e^{-\mu T})$.

How I'll read each prediction, all at the three smallest $\Delta t$ unless said.

- P1: D1's cost divided by the closed form's shape, $\frac{\sigma\sqrt{\Delta t}}{\delta}\sqrt{\log\frac{\delta^2}{2\pi\sigma^2\Delta t}}$. Holds if the three 95% intervals overlap. Fails if they are apart and move one way.
- P2: D1 over L. Holds if all three intervals exclude zero and overlap each other.
- P3: D0 over L, both versions. Holds if each interval sits inside plus or minus 0.05.
- P4: at every $\Delta t$. Holds if D0 with $\mu\Delta t$ is never below C where the interval excludes zero and is above it somewhere, and D0 with the exact chance agrees with C within its interval everywhere. D0 with the exact chance fills on the same buyer as C, so its half of P4 can't fail.
- The line on L against the best D1 is reported at every $\Delta t$.

If a reading rests on two intervals that only just overlap or only just miss, I'll double the paths at those points with new seeds and report both runs.

## 2026-12-04, a second million paths at four delays

Written after the first runs, following the last line of the entry above. At 0.1 and 0.2 ms the intervals for D1 against the closed form's shape overlap by less than a hundredth, and at 5 and 10 ms the interval for D0 with the exact chance just misses zero. I rerun those four delays with a million new paths each, seeds changed only in the run label, and report both runs. Nothing else changes.
