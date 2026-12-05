# Deviations from the predictions file

PREDICTIONS.md stays exactly as committed on 2026-12-02. Anything I change after that is written here, dated, before the affected arm is run.

## 2026-12-04, D1 limit price

A second reader pointed out that the D1 limit as written, $S(T_i) - c\,\sigma\sqrt{\Delta t}$, doesn't say what $S$ is. In Moallemi and Sağlam $S_t$ is the best bid (Section 2). A sell limit shaded below the bid would cross the moment it's placed, so the line can't mean what it literally says.

I keep $S$ as the bid, as in the paper, and add the missing spread. D1 now sets

$$L_i = S(T_i) + \delta - c\,\sigma\sqrt{\Delta t}$$

and holds it over $[T_i, T_{i+1})$. This is the paper's own shape for a safety margin. Section 4.2 writes the shaded limit as $\ell'_0 = S_0 + \delta - C\sigma\sqrt{\Delta t}$, shaded down from the continuous peg $L_t = S_t + \delta$ of Lemma 1. The only change from what I meant on 2026-12-02 is writing the $\delta$ down.

Fill rules for D1, both taken from Section 2.1 of the paper.

- A buyer arriving at $\tau$ fills the order if $L_i \le S_\tau + \delta$, using the bid at the moment of arrival.
- The order also fills if the bid reaches the limit, $S_\tau \ge L_i$. With $c\,\sigma\sqrt{\Delta t} \ge \delta$ that happens at once, which is a market order.

Nothing else in PREDICTIONS.md changes. The predictions P1 to P4, the grid for $c$, the parameters and the judging rule are as written. No D1 code had been run when this was written.

One note on symbols. The paper calls the buyer arrival rate $\mu$. PREDICTIONS.md uses $\lambda$, as Almgren does. They're the same quantity.
