# Rojček & Ziegler (2016), High Frequency Trading in Limit Order Markets: Equilibrium Impact and Regulation

## Citation
Jakub Rojček and Alexandre Ziegler (2016). *High-Frequency Trading in Limit Order Markets: Equilibrium Impact and Regulation*. Working paper, University of Zurich, version of March 9, 2016. SSRN [abstract 2624639](https://ssrn.com/abstract=2624639).

Authors in the order the title page gives them. My copy is the SSRN working paper, 47 pages including the title page. Page numbers in this note are the paper's own printed numbers (the title page is unnumbered, the introduction is p. 1). As far as I know this version isn't peer reviewed, and I didn't look for a later published one.

## Reading depth
I read the whole paper on 2026-12-02. That's the text, all 15 footnotes, the appendix on the model and the learning algorithm (pp. 23 to 28), the reference list, Tables 1 to 6 (pp. 33 to 38) and Figures 1 to 8 (pp. 39 to 46).

What I checked. The private value shares from the cumulative distribution on p. 10 (they give 30%, 40% and 30%, as p. 12 says). The 0.38% cancellation fee and the 0.001945 tax per side against the 3.89 average price (both reproduce). Every claim in Observations 1 to 7 against the table it rests on, row by row. The "Average welfare" row of every table against a population weighted average of the group rows. Whether the same setting printed in two tables gives the same numbers. And Figures 2, 4, 6 and 7 against the tables they plot. Script `rz_check.py` in my working folder.

What I read off charts, approximately. The book shapes in Figures 3 and 5 and the payoff lines on the right axis of the bottom panels in Figures 2 and 6, which has only two ticks. Values I give from those are rough.

What I couldn't check. Every number in the paper is the output of a simulated equilibrium. There is no code in the paper, so I can't rerun anything, and no table reports simulation error. The sensitivity runs the text mentions (other resting times, fees, taxes, bump sizes, information lags, and the random speed bumps) aren't shown.

## Core idea
Take the dynamic limit order market of Goettler, Parlour and Rajan (2005, 2009), add fast speculators with no private value, and solve for the equilibrium numerically. Then ask two things. What does adding fast traders do to spreads, depth and welfare? And what do five rules aimed at fast traders do once everyone has adjusted (minimum resting time, cancellation fees, a transaction tax, maker taker rebates, a speed bump on market orders)? (pp. 1 to 3, 6).

## Model
- One asset. The fundamental value jumps one tick, up or down, at Poisson rate λ_v = 0.1, so every 10 time units on average (pp. 7, 10).
- New traders arrive at rate λ = 0.25 and trade one share. A trader who hasn't traded comes back at rate λ_r = 1, or λ_r^h = 4 for a fast trader, and can then keep, cancel or replace the order (pp. 7 to 8, 10). Speed in this paper is just how often you get to look again. It is random, exponential, and there is no fixed delay anywhere in the baseline.
- Private values are −4, −2, 0, 2 or 4 ticks. Zero value traders are speculators and are 30% of arrivals. In the baseline half of them are fast (p. 12). Tick 1/8, discount rate 0.03 for everyone (p. 10).
- Under asymmetric information the slow traders see the fundamental value with a lag Δ = 2 (pp. 9, 11). Fast traders see it live.
- Orders go on a grid of seven prices around the fundamental value, and the book is tracked 7 ticks either side (p. 11). Traders condition on a reduced state, the quotes, the sizes at the quotes, the depth off them and the last trade (pp. 10, 24).
- Equilibrium is found with the Pakes and McGuire (2001) learning algorithm as used by Goettler et al., which simulates billions of events and updates beliefs about each action's payoff until they settle (pp. 25 to 28, Figure 8). The authors thank Goettler for sharing the code (title page footnote).

## The rules and how they are put in
- Minimum resting time of 1 unit. A trader who comes back early waits until the time is up and then acts on the state at that moment (p. 16).
- Cancellation fee of 0.015 per cancel or change, proceeds handed back equally (p. 17).
- Transaction tax of 0.1%, split between buyer and seller, proceeds handed back (p. 17).
- Maker taker of 0.01 charged to the taker and paid to the maker (pp. 17 to 18).
- Speed bump of 1 unit on market orders only. The order is held, then arrives as a marketable limit at the quote the trader saw. If the quote has moved away it rests in the book at that price, and the trader decides again on the next return (p. 18). Sizes from 0.25 to 5 units and random bumps between 0 and 1.5 are said to give similar results (pp. 18, 21), but only the 1 unit case is shown.

## Main results
- More fast traders, symmetric information (Table 1, p. 33). Going from no fast speculators to all fast, depth at the quotes rises from 1.419 to 2.569, the effective spread falls from 1.266 to 1.079 ticks and price discovery improves from 1.322 to 1.166. The quoted spread barely moves (1.610 to 1.575). Average welfare rises a little, 0.235 to 0.242. Slow speculators lose (0.069 to 0.035 before they vanish), investors gain a bit.
- Asymmetric information (Table 3, p. 35). The quoted spread first widens, 1.697 to 1.878 at 25%, and then narrows to 1.619 at 100%. The effective spread does the same. Price discovery worsens until 75% and only improves at 100%. This is the paper's point that fast traders help only once there are enough of them to compete with each other (pp. 13 to 14).
- Adding fast traders on top of the population (Tables 2 and 4). Market quality improves throughout. Average welfare falls (0.239 to 0.213 under symmetric information), which the weighted average shows is mostly the mix shifting towards low welfare fast traders. Under asymmetric information slow speculators end with negative welfare, −0.013 at 25% (Table 4, Figure 7).
- Rules (Tables 5 and 6, pp. 37 and 38). None raises investor welfare. Resting time and rebates move welfare from fast to slow speculators. Resting time cuts the fast traders' cancellation ratio from 72.4% to 7.9%. Cancellation fees cut depth off the quotes from 5.822 to 2.466 and push slow speculators' execution time from 4.9 to 21.4 units. The tax costs about its own size and does little else. Rebates widen the effective spread (1.176 to 1.275, and 1.530 to 1.939 under asymmetric information) and slow execution for everyone.
- The speed bump is the one closest to my question. It narrows the quoted spread (1.615 to 1.265), more than doubles depth (1.976 to 4.592 at the quotes), but worsens price discovery and noise slightly, cuts slow speculators' welfare (0.050 to 0.034) and leaves investors about where they were. Everyone sends more market orders, because a held market order can now come back at a slightly better price, and the fast traders cancel far less (72.4% to 29.0%) and fill more of their trades with limit orders (47.0% to 74.1%) (Table 5, p. 21).

## Limits
- It's a simulation of one stylised market. Every result depends on the parameter values on pp. 10 and 11, and the robustness claims (pp. 16 to 22) are described, not shown.
- No standard errors or run to run spread on any number. Some of the differences the text reads as effects are in the third decimal (Table 1 quoted spread 1.610, 1.611, 1.615), so I can't tell which are real.
- Time is in model units. The tables label the resting time and bump "1.0s" and the random bump is described in seconds (p. 21), but nothing ties a unit to a clock. On the model's own clock a fast trader looks again every 0.25 units and the value moves every 10, so it's a world of seconds at best, not milliseconds.
- One share per trader, one market, no front running (p. 22). The fee levels are large next to the asset. The 0.01 taker fee is 0.26% of the 3.89 average price, and US access fees are capped at $0.003 a share as I remember Reg NMS, so "in line with actual pricing" (p. 18) holds in cents, not as a share of price.

## Slips and inconsistencies I found
- The same asymmetric setting is printed three different ways. Fast traders at 15% of the market, half the speculators, is the 50% column of Table 3, the 15% column of Table 4 and the base case of Table 6. Under symmetric information the matching three columns (Tables 1, 2 and 5) agree in every row I compared. Under asymmetric information they don't. Table 3 has a quoted spread of 1.780 and effective spread of 1.452, while Table 4 and Table 6 have 1.844 and 1.530. Table 6's base column mostly copies Table 4, but its depth (1.596, 3.865) matches neither (Table 4 has 1.594, 3.732), its average welfare is 0.239 where Table 4 says 0.250, and two of its execution times (3.968 and 4.141) are Table 3's, not Table 4's.
- Table 4's average welfare row looks offset. A population weighted average of the group rows matches the printed average within 0.002 in Tables 1, 2 and 3 and in both base cases, but Table 4 comes out 0.007 to 0.010 lower than printed in every column (0.240 against 0.250 at 15%). Under resting time and the bump the gap is 0.003 to 0.004. Under cancellation fees the printed average is about 0.010 below the weighted one in both Tables 5 and 6. That one might be because the fee is counted in the average and not in the groups, but the paper doesn't say.
- Table 6's transaction tax column gives slow speculators and 2 tick investors execution times of 4.936 and 3.387, the same to three decimals as Table 5's tax column. That looks copied across.
- Observation 7 says speed bumps raise execution time for all trader groups. In Table 6, 2 tick investors go from 4.141 to 3.919, so down.
- Observation 3 ends by saying resting time "results in wider spreads" (p. 19). The same page says it narrows both spreads under asymmetric information (1.844 to 1.670 quoted, 1.530 to 1.463 effective), and under symmetric information only the effective spread widens. The conclusion then lists lower trading costs under resting time as a plus (p. 22).
- Observation 3 says the fast traders' loss is "exactly offset" by slow speculators' gain. That holds in Table 5 (−0.007 and +0.007) but not in Table 6 (−0.009 and +0.007).
- Observation 2 says fast traders supply more liquidity than investors (p. 14). By the share of their trades done with limit orders, they are below 2 tick investors at 25% and 50% fast (33.8% and 47.0% against 52.3% and 51.5%, Table 1) and only above them at 75% and 100%.
- The abstract says the presence of fast traders "always improves market quality under symmetric information". In Table 1 the effective spread goes up from 1.266 to 1.298 at 25%, and the quoted spread drifts up to 1.615 at 50% before falling.
- Under asymmetric information the text says competition then "leads to an improvement in all market quality measures" (p. 14). In Table 3 price discovery and noise keep getting worse up to 75%, and only the 100% column beats the no fast trader case on every measure.
- On p. 13 the slow speculators' limit order payoff is "the intercept of the solid blue line" in Figure 2. In the legend the solid blue line with stars is the slow speculators' share of market orders, and their limit order payoff is the dotted line. The comparison the text makes still holds on my reading of the chart.
- On p. 13 the profit from lifting a stale order is "constant at one tick (0.125)". On my rough reading of the right axis in Figure 2 the market order lines sit nearer 0.10. With only two ticks on that axis I wouldn't push it.
- Footnote 8 (p. 14) says Bernales (2014) missed the dip because it sits between 0% and 20% and Bernales used 20% steps. A step from 0% to 20% would still show the dip if 20% is worse than 0%, as 25% is here. Maybe those steps start elsewhere, but as written the reason doesn't follow.
- In Figure 5 I read about 18.5 shares on the buy side of the book at 25% fast, against 4.281 plus 11.576, about 15.9, in Table 2. Figure 3 at both shares and Figure 5 at 15% agree with their tables within about half a share. I'm not sure the table's depth and the figure's average book are the same quantity, so this is only a flag.
- Small ones. "Maollemi and Saglam (2013)" (p. 4). "NYSA Arca" (p. 2). "O'Donough" in the text (p. 6) and "O'Donoghue" in the references. "are are" (p. 21). Budish, Cramton and Shim is 2015 in footnote 4 and 2013 in the references. Hendershott, Jones and Menkveld is 2011 in the text and 2010 in the references with volume 66. Table 2's 25% row repeats 0.011 for slow speculator welfare from the 22.5% row, which may be real.

## What it means for my work (my own inference)
- It cites Moallemi and Sağlam once, as showing that fast traders impose costs on slower ones (p. 4), and doesn't test the closed form. There is no √Δt, no price path during a delay, and speed is a random monitoring rate. My "no direct test found in my search" stands.
- The speed bump is the nearest thing in my reading so far to the taker leg of 02, a market order that reaches the book a fixed time late. Their rule for what happens on arrival matters. A held market order becomes a marketable limit at the price the trader saw, and if the market has moved away it rests rather than chasing (p. 18). In a replay I have to choose the same thing. Fill at whatever is there, cancel, or rest at the old price. That choice changes what "cost of delay" even means, so I want it stated in the prereg draft next time I revise it, not decided after I see results.
- Inside the model, a bump leads everyone to send more market orders, because the delay can improve the fill (Table 5). That is a reminder that delay cost isn't one signed thing. Over one bump interval the price can come back to you. A replay with σ√Δt in mind should look at the whole distribution of outcomes, not only the mean.
- It gives no delay curve. Only the 1 unit bump is shown, and the 0.25 to 5 unit runs are summarised as "similar". So nothing here to fit or compare against.
- The equilibrium point keeps coming back. Other traders change strategy when delays change (cancellations collapse, market order use jumps). A replay holds their behaviour fixed, so it measures my cost of being late against today's book, not against the book that would form if I were always late. Same limit as in Menkveld and Zoican and in Foucault, Kozhan and Tham.
- No change to the 02 plan. The arrival rule question goes on the list for the next prereg draft revision.

## Used in
02 literature check (no preregistration yet), as a model where speed is a monitoring rate and where a fixed delay on market orders is one of the rules tested.

## Open questions
- Is there a later or published version with simulation errors and the sensitivity runs shown?
- Which of the three versions of the asymmetric base case is right.
- What "1.0s" means in a model whose clock has no units.

## Version check, 2026-12-03
SSRN still carries the March 9, 2016 revision I read (Swiss Finance Institute Research Paper 15-23), and the papers that cite it, including Baldauf and Mollner (2020) and a 2020 JFQA paper, cite that working paper. I found no journal version and no later revision. Reading depth unchanged.
