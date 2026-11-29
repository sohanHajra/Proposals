# Ende, Uhle & Weber (2011), The Impact of a Millisecond

## Citation
Bartholomäus Ende, Tim Uhle and Moritz C. Weber (2011). *The Impact of a Millisecond: Measuring Latency Effects in Securities Trading*. Wirtschaftsinformatik Proceedings 2011, paper 116, 10th International Conference on Wirtschaftsinformatik, Zurich. Read from the AIS eLibrary copy, 12 pages including the cover sheet.

## Reading depth
I read the whole paper. Its figures are charts whose main numbers the text states, and I quoted only numbers from the text and tables.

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

## Limits
- A probability of change, not a cost, except for the market order case. Passive strategies get no cost at all (p. 10).
- Any change in the bid price counts as harmful for a passive buyer, which overstates harm.
- Ten days in 2009, one venue, top of book only.
- Small slip. The standard deviation of lifetime for E.ON in Table 3 is printed as "22,342 ,758" and Siemens has none.

## What it means for my work (my own inference)
- An elasticity of 0.9 for the chance of a change is not comparable with the 0.3 to 0.4 that the Moallemi and Sağlam formula implies for cost at small r. Different quantities, so I don't put them side by side as a test.
- Its intraday pattern is a reason for 02 to sample episode starts evenly across the day, which the draft already does.

## Used in
02 literature check (no preregistration yet).
