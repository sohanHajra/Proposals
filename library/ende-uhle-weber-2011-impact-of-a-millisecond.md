# Ende, Uhle & Weber (2011), The Impact of a Millisecond

## Citation
Bartholomäus Ende, Tim Uhle and Moritz C. Weber (2011). *The Impact of a Millisecond: Measuring Latency Effects in Securities Trading*. Wirtschaftsinformatik Proceedings 2011, paper 116, 10th International Conference on Wirtschaftsinformatik, Zurich. Read from the AIS eLibrary copy, 12 pages including the cover sheet.

## Reading depth
I read the whole proceedings paper, first as text, quoting only numbers from the text and tables. On 2026-11-30 I went back through every figure and table in the proceedings PDF itself. I had also looked at the same charts in the version reprinted as Paper 4 of Ende's 2015 Frankfurt doctoral thesis (pp. 123 to 147, retitled "Business Value of Low Latency Technology"). Figures 5 to 9 and Table 4 of the proceedings match Figures 18 to 22 and Table 20 there. Values from the figures are read off the charts and approximate.

## Core idea
Over a delay, the top of the book can change against you. The paper measures how often that happens on Xetra for delays of 1 to 100 ms, for four simple strategies (buy or sell, with market or with limit orders), and calls it order book fluctuation (pp. 4 to 6).

## Data and method
- Six DAX stocks in three size groups, ten trading days from August 31 to September 11, 2009, top ten levels from Thomson Reuters Tick History at millisecond stamps, continuous trading only (pp. 6 to 7, Table 3).
- A window slides through every millisecond of each 15 minute interval and checks whether a change that hurts the strategy happens within x ms, for x of 1, 2 and 5 to 100 in steps of 5 (p. 7).

## Main results
- The chance of a harmful change has a strong intraday pattern, with a jump near the US open (p. 8).
- It rises with latency in a "slightly concave" way in every interval, stock and strategy. As a rule of thumb, 1% more latency means 0.9% more chance of a harmful change (p. 8).
- Larger stocks see about twice the chance of smaller ones at 50 ms (p. 9).
- For a buyer using market orders at 50 ms, the expected cost from price changes is 0.0093 to 0.0625 bps across stocks and intervals, 0.0282 bps on average (Table 4, p. 10).
- They cite the Moallemi and Sağlam working paper and call its concave cost of latency "congruent" with their finding (p. 4).

## The figures
- Figures 1 to 4 (pp. 28 to 31) are setup, not results. One market maker's inventory on Chi-X, the timing of order and information, the four strategy cells, and a sketch of a buy order slipping back in the bid queue.
- Figure 5 (p. 33), Siemens at 10 ms. The chance of a harmful change for all strategies together runs from about 1.3% at the open down to about 0.5% at midday, then jumps to about 2.3 to 2.4% at 15:30, when US trading opens, and eases to about 1.6% by the close. The four single strategies sit at about a third of that and move together.
- Figure 6 (p. 33), E.ON, buy with market orders, 10 to 100 ms. Each curve has the same daily shape, and longer delays scale it up. At 100 ms the peak after the US open is about 4%.
- Figure 7 (p. 33), the day average for the same case against latency. It goes from about 0.15% at 5 ms to about 2.15% at 100 ms, almost a straight line with a slight bend, and the fitted log regression sits on it. Twenty times the latency gives about fourteen times the chance, which matches the 0.9 rule.
- Figure 8 (p. 34), 50 ms by size group. Large stocks peak at about 5.5% after the US open against about 2.2% for small ones, about twice as high on average, as the text says. At midday the three groups are much closer.
- Figure 9 (p. 34), E.ON. The average size of a change in the bid falls through the day, from about 2.95 bps in the first interval to about 2.1 bps late, with a fitted downward line. The text says volume changes show no stable trend.

## Limits
- A probability of change, not a cost, except for the market order case. Passive strategies get no cost at all (p. 10).
- Any change in the bid price counts as harmful for a passive buyer, which overstates harm.
- Ten days in 2009, one venue, top of book only.
- Small slips. The outline on p. 28 puts the results in section 6, the discussion in 7 and the conclusion in 8, one higher than the paper's own numbering. The standard deviation of lifetime for E.ON in Table 3 is printed as "22,342 ,758" and Siemens has none.

## What it means for my work (my own inference)
- An elasticity of 0.9 for the chance of a change is not comparable with the 0.3 to 0.4 that the Moallemi and Sağlam formula implies for cost at small r. Different quantities, so I don't put them side by side as a test.
- Its intraday pattern is a reason for 02 to sample episode starts evenly across the day, which the draft already does. The size of the jump at the US open in Figure 18, roughly three to four times the midday level at 10 ms, is a reason to report 02 results by time of day as well as pooled.

## Used in
02 literature check (no preregistration yet).
