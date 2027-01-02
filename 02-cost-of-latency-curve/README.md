# 02 Cost of Latency Curve

Does the cost of latency on real order books follow Moallemi and Sağlam (2013)? Their closed form says that for a trader working a limit order, the cost of delay as a share of the cost of immediacy depends on one ratio, r = σ√Δt/δ, the price move over the delay against the spread. If that's right, costs across very different assets and delays should fall on one curve against r, and the curve should bend like a square root with a log term.

## Status

🟡 In progress, updated 2027-01-01. No preregistration yet and no test data opened.

The replay engine is built and checked. It gives back the model's LC on simulated books and has replayed the build days of all 120<!--nc--> drawn symbols. Ten checks fixed in advance in [STRESS_TESTS.md](STRESS_TESTS.md) found two things that count against the replay. The premium is rounded down to the tick, and the delayed trader lost its queue place on every same price resend, which a rule set before the rerun fixes. The noise floor then failed at most delays, so episodes now start every 10<!--nc--> s instead of 30<!--nc--> s, set after that look and disclosed in [ENGINE.md](replay/ENGINE.md). On that grid the median LC at 1<!--nc--> ms over the 85<!--c:g3.kept--> days with a positive denominator is -0.004<!--c:g3.k.1.med3-->, against the model's 0.024<!--c:g3.model.1-->, and 1<!--nc--> and 10<!--nc--> ms stay below what the replay resolves. Details are in the [notebook](LAB_NOTEBOOK.md).

- [Proposal](PROPOSAL.md)
- [Literature review](LITERATURE_REVIEW.md)
- [Step 0 rules](step0/SPEC.md)
- [Lab notebook](LAB_NOTEBOOK.md)
- [Integrity log](INTEGRITY_LOG.md)
- [Model check](model-check/README.md), with its [predictions](model-check/PREDICTIONS.md) written before any simulation code
- [Solver](solver/README.md), the exact model for any parameters, with its [checks](solver/PREDICTIONS.md) written before the code, and the [tick model](solver/PREDICTIONS_tick.md) beside it
- [Replay](replay/README.md), being built on build days only. So far the book, the Tardis loaders, the queue rules from 01, the build day inputs, the engine in plain and compiled form, its [recovery test](replay/RECOVERY_TEST.md), and the runner for real days

## Step 0. Is there anything to test?

The closed form only applies when r is below about 0.40<!--nc-->. Bitcoin is far outside that, so before writing anything down I checked how many crypto perpetuals sit inside it. I took every Binance USDT perpetual listed across the day, with no picking, and measured spread and volatility. Nothing about latency cost was computed.

| Day | Perpetuals | Active | Below 0.40<!--nc--> at every delay, 1<!--nc--> to 500<!--nc--> ms | Spread of r |
|---|---|---|---|---|
| 2026-11-01, Sunday | 758<!--c:s0.sun.universe--> | 610<!--c:s0.sun.usable--> | 463<!--c:s0.sun.below_all--> | 671<!--c:s0.sun.span--> times |
| 2026-10-01, Thursday | 742<!--c:s0.thu.universe--> | 692<!--c:s0.thu.usable--> | 464<!--c:s0.thu.below_all--> | 490<!--c:s0.thu.span--> times |

The bar I set beforehand was 15<!--nc--> symbols and a tenfold spread, so both days pass easily.

The catch is who those symbols are. Of the 154<!--c:s0.thu.busy.symbols--> busiest perpetuals on the Thursday, only 20<!--c:s0.thu.busy.below_500ms--> are below 0.40<!--nc--> at 500<!--nc--> ms. Most of the range comes from thin books with wide spreads, and Bitcoin sits at r of 17.0<!--c:s0.thu.btc100--> at 100<!--nc--> ms. A curve fitted on crypto alone could end up tracking how thin a book is rather than r. US stocks have deep books and small r together, so I plan to add Nasdaq and NYSE full depth data, with the stocks chosen by a written rule.

## Limits

Each limit says how it ends, fixed, planned with a date, or why it can't be fixed. The full list, entry by entry, is in the [lab notebook](LAB_NOTEBOOK.md) under 2026-12-27.

From Step 0
- Whether the cost of latency is big enough to measure above the noise, since thin books mean few fills. On the 30<!--nc--> s grid the noise floor put most delays below what the replay resolves, so on 2027-01-01, after that look, episodes moved to every 10<!--nc--> s and the noise floor to 1<!--nc--> h blocks. On the new grid 1<!--nc--> and 10<!--nc--> ms still fail it on the build days, 70<!--c:g3.b360.k.1.n2se--> and 46<!--c:g3.b360.k.10.n2se--> of 85<!--c:g3.kept--> kept days, and 50<!--nc--> to 500<!--nc--> ms clear it, so H3 in this arm would start at 50<!--nc--> ms. No further change to the grid or the horizon without Sohan's explicit go. Details in the notebook.
- More than one venue, or more than two days. The Nasdaq and NYSE arms start with the first equity build day, bought 2027-01-02 to 01-05, and the two days are now build days, never test days. A second crypto venue would come after release.
- Exact tick sizes, inferred from the prices seen that day. They get checked against Binance's contract data when the symbols are drawn, 2026-12-28.
- The order of events in git. I wrote the rules before running anything but committed them afterwards. Can't be fixed, it's history.

From the build so far
- On the crypto build days the mid changes less than once per delay window on average in all but one cell and then jumps, so the Brownian bid in the model may be the wrong yardstick at short delays. Worked on with a tick model beside it ([spec](solver/PREDICTIONS_tick.md), 3e60166, e96ea74). Its jump law is now the day's own mid changes. The value it's measured against is still open, since Moallemi and Sağlam's value without latency only holds up when buyers are also timed inside the slot ([results](solver/results/tick_slot_models.json)). Decided before the preregistration, by 2027-01-13.
- σ, μ and the mid change counts cover three symbol days, not the drawn 60<!--nc-->. The drawn symbols' files come from 2026-12-28, as fast as the free Tardis limit allows. A paid plan is well past the 02 budget.
- The taker order count can merge two orders in one millisecond. Can't be fixed with the free files, which carry no order id.
- NYSE's start of day is read from Databento's docs only. The first NYSE build day file settles it, 2027-01-02 to 01-05.
- The two failing solver checks, B2 and B5, are found but not explained. I'll try for a worked explanation before the lock, 2027-01-10 to 01-13.
- The tick runner and the solver default to different slot models. replay/tick_inputs.py runs the path model unless told otherwise, fixed on 2026-12-28 to match the primary in the draft. solver/msdp/tick.py still defaults to net, so a call that leaves the slot model out gets net, and the solver's tick checks and the first tick run, results/tick, ran on it. Switching that default would change what those checks compute, so it isn't switched. The plan, once Sohan agrees, is to make the slot model a required argument by 2027-01-07, with every caller that relies on net naming it and the tests giving the same values.

## Rerunning Step 0

From this folder, `make env` builds the 01 environment (Python 3.12<!--nc-->, pandas 3.1.1<!--nc-->, numpy 2.5.4<!--nc-->, pinned in 01's lock file). `make step0 DAY=2026-10-01` downloads every symbol's free Tardis file for that day and rebuilds the table, which takes a while. `make summary DAY=2026-10-01` rebuilds the summary from the committed per symbol table. Nothing in Step 0 is random, so there's no seed to set. `make verify` checks the numbers on this page against the results files.

## Checking the model before testing it

Before taking the closed form to real books I rederived it and simulated the model it comes from, with the paper's Goldman Sachs parameters. The algebra matches the paper at every step I redid but one small bound in Section 4.3 whose conclusion still holds, and the closed form tracks the exact cost of their model well at short delays, 1.95%<!--c:mc.cor1.1ms--> against 1.87%<!--c:mc.dp.1ms--> at 1 ms. I also simulated Almgren's objection, that repricing only at fixed times costs about as much as latency. In his version it costs about 0.84<!--c:mc.d1l.0_05ms--> of the latency cost at the shortest delays. A replay with a fixed delay can't tell those two apart, so the preregistration has to say which one it measures. Details in [model-check](model-check/README.md).

## Next

The literature review is closed, and no direct test of the closed form on order books turned up in my search. The model check is done (above). Next is a preregistration with the symbol rule, the tests and what would count as a failure.

The equity data is chosen. I'm buying Nasdaq and NYSE full depth order book data from Databento by the request, priced before each download, rather than on a monthly plan. More Nasdaq days may come from a course data set if I get permission to use them.
