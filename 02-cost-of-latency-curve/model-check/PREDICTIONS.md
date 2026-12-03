# Model check predictions

Written 2026-12-02, evening, US Central. No simulation code for this check exists yet, and I haven't finished rederiving the closed form. I'm committing this before either, so the predictions can't drift toward whatever the simulation shows.

## Why this check

02 tests the Moallemi and Sağlam (2013) closed form for the cost of latency on real order books. Before that, I want to see the formula hold inside its own model. There's also an open question about what the formula measures. In an invited comment on the paper (INFORMS OR Forum, 2013), Almgren argues that the cost comes from the order not being repriceable within an interval, not from latency. The authors replied on the same page that his version mixes discrete decision times with not knowing the price the buyer trades at. This check puts both readings into one simulation.

## Setup

One seller works a limit order for one share. The bid follows a random walk with volatility $\sigma$, impatient buyers arrive as a Poisson process with rate $\lambda$, and a buyer fills the order if its price is within $\delta$ of the bid. If nothing fills by the horizon, the seller sells at the bid. Parameters are the paper's Goldman Sachs example (their Figure 7). Every arm uses the same price paths and buyer arrivals.

Cost is the loss against the continuous arm as a fraction of the cost of immediacy, as in the paper's Definition 1.

## The four arms

- C, continuous: the seller sees the bid at every instant and reprices at once. This is the benchmark.
- D0, their discretization (Section 4.3): repricing only at times spaced $\Delta t$ apart, with the live bid seen at each one. A buyer inside an interval fills against the bid at the start of that interval.
- D1, Almgren's discretization: same as D0, but a buyer fills against the bid at the moment the buyer arrives. The seller sets the limit at $S(T_i) - c\,\sigma\sqrt{\Delta t}$, with $c$ chosen on a fixed grid for each $\Delta t$. Because the policy is restricted to that grid, its cost is an upper bound on the best D1 policy.
- L, their latency model (Section 4.2): the seller decides at each grid time, and the order reaches the market $\Delta t$ later.

$\Delta t$ runs over about four orders of magnitude. D0 is run twice, once with fill probability $\lambda\Delta t$ per interval and once with $1 - e^{-\lambda\Delta t}$.

## Predictions

These are each side's predictions as I read them, not mine.

- P1, Almgren: the cost of D1 grows like $\sqrt{\Delta t \log(1/\Delta t)}$.
- P2, Almgren: the ratio of D1's cost to L's cost settles at a positive constant as $\Delta t$ shrinks.
- P3, the authors' framing: D0's cost is of lower order than L's, so the ratio of D0 to L goes to zero.
- P4, Almgren's side point: with $\lambda\Delta t$, D0 comes out slightly better than C. With $1 - e^{-\lambda\Delta t}$, the two agree within simulation error.

One thing has to hold by construction. L can't cost less than the best D1 policy, since any L policy is open to D1. If the grid D1 policy breaks this, it's grid coarseness or a bug, and I'll report it either way.

## How I'll judge them

"Settles" and "goes to zero" are judged on the three smallest $\Delta t$ values, using 95% intervals from at least a million simulated paths per point, with more paths where an interval overlaps the competing prediction. I'll report every run, including any I redo after fixing a bug, and say why it was redone. This check doesn't change the 02 headline test.
