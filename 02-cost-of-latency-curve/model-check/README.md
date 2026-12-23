# Model check

Before testing Moallemi and Sağlam's closed form on real order books, I checked it inside its own model, using their Goldman Sachs parameters (their Figure 7).

## Bottom line

Inside the model the closed form holds up. Every step of the algebra I redid matches the paper but one, the lower side of a bound in Section 4.3, where my rederivation gives a slightly larger constant and the same conclusion. A simulation of their latency model agrees with the exact dynamic program at all thirteen delays I ran, from 0.05 to 500 ms. The closed form sits a little above the exact cost at short delays, 1.95%<!--c:mc.cor1.1ms--> against 1.87%<!--c:mc.dp.1ms--> at 1 ms, and below it at 500 ms, 21.2%<!--c:mc.cor1.500ms--> against 24.1%<!--c:mc.dp.500ms-->.

Almgren's question gets a split answer. Their own discrete model without latency costs nothing I can measure, as they say. Almgren's version of it, where a buyer trades against the bid at the moment it arrives, costs about 0.84<!--c:mc.d1l.0_05ms--> of the latency cost at the shortest delays, and that ratio has stopped moving there. So a delay of Δt and repricing only every Δt cost about the same order, as Almgren says. What the model can't tell me is which one a real replay measures, which is the point I carry into 02.

> **Rederived or only followed**
>
> Rederived by hand and checked in sympy ([DERIVATION.md](DERIVATION.md), [algebra/check.py](algebra/check.py)): the one slot Bellman equation (10) and (11), the values in Lemmas 1 and 2, the small delay expansion that gives the leading term of Theorem 3, where the ends of Theorem 2's interval come from, and Corollary 1.
>
> Followed but not redone: the proof that the optimal policy is a peg (Appendix A), existence, uniqueness and the bounds of Theorem 2 (Appendix B), the error rate in Theorem 3 (Appendix C), and the jump results (Appendix D, which has no proofs).
>
> Checked by simulation only: everything to do with Almgren's version, which has no closed form.

## What I ran

Five arms on the same price paths and the same buyers, as fixed in [PREDICTIONS.md](PREDICTIONS.md) before any code existed, with the details filled in [DEVIATIONS.md](DEVIATIONS.md) before the first run. C reprices continuously. D0 reprices every Δt with a buyer trading against the bid at the start of its slot, once with chance μΔt per slot and once with the exact Poisson chance. D1 is Almgren's version. L is their latency model, priced from the exact dynamic program. A million paths per delay, and a second million at four delays where the first run left a reading on the edge.

![cost against latency](results/cost_vs_latency.png)

![the arms side by side](results/arms.png)

## The predictions

| | Whose | Reading | Result |
|---|---|---|---|
| P1 | Almgren | D1 grows like the closed form's shape | Mostly. D1 over that shape stays between 0.80<!--c:mc.p1.low--> and 0.82<!--c:mc.p1.high--> at the three shortest delays with no direction. In the rerun the 0.1 and 0.2 ms intervals just miss each other, so it passes the first run and is in between on the second |
| P2 | Almgren | D1 over L settles above zero | Holds, both runs |
| P3 | Moallemi and Sağlam | D0 over L goes to zero | Holds. Both versions are within 0.001<!--nc--> of zero at the shortest delays, point estimates |
| P4 | Almgren | D0 with μΔt beats C slightly, with the exact chance it ties | Holds. With μΔt it beats C by 1.64%<!--c:mc.d0b.500ms--> at 500 ms, where the exact gap is 1.59%<!--c:mc.d0bx.500ms-->. With the exact chance its intervals missed zero at 5<!--nc-->, 10<!--nc--> and 100<!--nc--> ms in the first run, for an arm that can't differ from C in expectation. That's a little more often than chance would give, and is the one thing here I'd look at again (see the limits). The 5 and 10 ms reruns cover zero |

PREDICTIONS.md also says L can't cost less than the best D1. That isn't strictly true, since the two fill buyers against different bids, so I report it as a comparison. D1 is cheaper at every delay, by about a sixth at short delays and a quarter at 500 ms (D1 over L is 0.75<!--c:mc.d1l.500ms--> there).

## Figure 7

With the slots counted as Section 3 has them, the exact cost at 500 ms is 24.1%<!--c:mc.dp.500ms-->. Figure 7 shows about 22.5%<!--cite-->. With one more slot, which is how Figure 6 draws it (the values reach zero at t = 10 s), I get 22.6%<!--c:mc.dp1.500ms-->. Either way the last price is shaded by 2.06<!--c:mc.shade.50ms-->, 1.65<!--c:mc.shade.250ms--> and 1.44<!--c:mc.shade.500ms--> standard deviations at 50, 250 and 500 ms, against 2.1<!--cite-->, 1.6<!--cite--> and 1.4<!--cite--> in their Figure 5.

## Limits

- One set of parameters, Goldman Sachs on one day in 2010. The model's own assumptions all stay in, a Brownian bid, a fixed spread, buyers who ignore prices.
- D1 holds one shading for the whole 10 s, picked from a grid, so its cost is an upper bound on the best D1 policy. A policy that changes over time would make D1 cheaper still.
- The simulated D0 arms, which should match known values exactly, missed them by more than two standard errors at four or five of thirteen delays in the main run, in both directions. The latency model never did. I followed it up on 2026-12-07 (`make d0check`, results/d0_check.json). Batch means from the same batches give error bars about 0.96<!--c:d0.se_ratio--> as wide as the ones I used, so the error bars weren't too narrow, and the P1 reading on the rerun stays in between. Then 20<!--nc--> million fresh paths each at 10<!--nc-->, 100<!--nc--> and 500<!--nc--> ms, with the rule written down before the run. No z score went past 1.25<!--c:d0.maxz--> and the six together give p = 0.72<!--c:d0.p-->. So no sign of a bias in the D0 code. The misses in the main run look like an unlucky draw, though I can't rule out something small that only shows at the delays I didn't rerun.
- None of this says anything about real books. It only says the formula is right about its own model.

## Rerunning

`make env` sets up Python with the pinned packages in requirements.txt, then `make all` reruns the algebra, the dynamic program, every simulation batch with its seed, and the figures. The simulations took about forty minutes on two cores, reruns included. The dynamic program itself moved to [../solver](../solver/) on 2026-12-23 so the rest of 02 can use it. sim/model.py imports it from there, and rerunning `make dp` with the moved code gives the same dp.json byte for byte apart from the commit it names. [results/runs.json](results/runs.json) lists every batch run, with its seed and the commit it ran from. A commit marked with changes there had only uncommitted results and the figure script beside it, not changed simulation code.
