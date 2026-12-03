# Almgren (2013), Response to "The cost of latency" by Moallemi and Sağlam

## Citation
Robert Almgren (2013). *Response to "The cost of latency," by Ciamac Moallemi and Mehmet Sağlam*. Invited comment, INFORMS Operations Research Forum, posted October 8, 2013, with the authors' reply on the same page. [Forum page](https://www.informs.org/Blogs/Operations-Research-Forum/OR-Forum-The-Cost-of-Latency-in-High-Frequency-Trading). The journal's introduction to the forum piece (Operations Research, [doi:10.1287/opre.2013.1211](https://doi.org/10.1287/opre.2013.1211)) points readers to it.

A one page comment, not a refereed paper. Almgren was at NYU and Quantitative Brokers at the time.

## Reading depth
I read the comment and the authors' reply in full on 2026-12-02. Both are short. I didn't redo Almgren's calculation, only followed it.

## Core idea
In Section 4.3 of Moallemi and Sağlam, the model with discrete decision times only fills the limit order if it sits within a margin of the bid at the start of each interval. Almgren argues this is the wrong way to discretise. The bid keeps moving inside the interval by an amount of order √Δt, the same size as the move from one interval to the next. If the order is filled against the bid when the impatient buyer actually arrives, a limit placed at the interval's starting price misses about half the time. The best fix shades the price by roughly a constant times √Δt, and the cost comes out of order √(Δt |log Δt|), the same order as the paper's latency cost. So Almgren reads most of the effect as coming from not being able to reprice inside a finite interval, not from latency as such.

A side point. Using λΔt in place of 1 − e^(−λΔt) makes the discrete value slightly exceed the continuous one. With the exact probability the two match.

## The authors' reply
Their main result, a cost of order √Δt log(1/Δt), is robust to choices like this one. Section 4.3 was meant to separate two things, decisions made only at discrete times and not knowing the price the buyer will trade at. Almgren's version has both, since the buyer's price is unknown when the limit is set, so it is no surprise that it matches the latency order, and it doesn't separate the two.

## What it means for my work (my own inference)
- The disagreement looks to me mostly like one about naming. Both sides agree that a price which can't be updated while the market moves costs of order √Δt log(1/Δt). They differ on whether staleness inside an interval should be called latency.
- For 02 this matters for the design. A replay at a fixed delay can't tell a decision delay from a repricing interval unless both are varied separately.
- The model check runs four arms on the same random numbers to see how much the cost depends on the fill rule. The predictions were written before any code, in [PREDICTIONS.md](../02-cost-of-latency-curve/model-check/PREDICTIONS.md).
- It is not a test on data and nothing in it changes "no direct test found in my search".

## Used in
[02-cost-of-latency-curve](../02-cost-of-latency-curve/), the literature review and the model check.

## Open questions
- How exactly Almgren's shaded limit maps onto the matching arm of the model check is still open, and is logged in the 02 integrity log. It has to be settled before that arm is run.
