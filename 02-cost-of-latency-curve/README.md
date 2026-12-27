# 02 Cost of Latency Curve

Does the cost of latency on real order books follow Moallemi and Sağlam (2013)? Their closed form says that for a trader working a limit order, the cost of delay as a share of the cost of immediacy depends on one ratio, r = σ√Δt/δ, the price move over the delay against the spread. If that's right, costs across very different assets and delays should fall on one curve against r, and the curve should bend like a square root with a log term.

## Status

🟡 In progress. The feasibility check (Step 0) is done and the replay is being built. No preregistration yet and no test data opened. Updated 2026-12-27.

- [Proposal](PROPOSAL.md)
- [Literature review](LITERATURE_REVIEW.md)
- [Step 0 rules](step0/SPEC.md)
- [Lab notebook](LAB_NOTEBOOK.md)
- [Integrity log](INTEGRITY_LOG.md)
- [Model check](model-check/README.md), with its [predictions](model-check/PREDICTIONS.md) written before any simulation code
- [Solver](solver/README.md), the exact model for any parameters, with its [checks](solver/PREDICTIONS.md) written before the code
- [Replay](replay/README.md), being built on build days only. So far the book, the Tardis loaders, the queue rules from 01 and the build day inputs

## Step 0. Is there anything to test?

The closed form only applies when r is below about 0.40<!--nc-->. Bitcoin is far outside that, so before writing anything down I checked how many crypto perpetuals sit inside it. I took every Binance USDT perpetual listed across the day, with no picking, and measured spread and volatility. Nothing about latency cost was computed.

| Day | Perpetuals | Active | Below 0.40<!--nc--> at every delay, 1<!--nc--> to 500<!--nc--> ms | Spread of r |
|---|---|---|---|---|
| 2026-11-01, Sunday | 758<!--c:s0.sun.universe--> | 610<!--c:s0.sun.usable--> | 463<!--c:s0.sun.below_all--> | 671<!--c:s0.sun.span--> times |
| 2026-10-01, Thursday | 742<!--c:s0.thu.universe--> | 692<!--c:s0.thu.usable--> | 464<!--c:s0.thu.below_all--> | 490<!--c:s0.thu.span--> times |

The bar I set beforehand was 15<!--nc--> symbols and a tenfold spread, so both days pass easily.

The catch is who those symbols are. Of the 154<!--c:s0.thu.busy.symbols--> busiest perpetuals on the Thursday, only 20<!--c:s0.thu.busy.below_500ms--> are below 0.40<!--nc--> at 500<!--nc--> ms. Most of the range comes from thin books with wide spreads, and Bitcoin sits at r of 17.0<!--c:s0.thu.btc100--> at 100<!--nc--> ms. A curve fitted on crypto alone could end up tracking how thin a book is rather than r. US stocks have deep books and small r together, so I plan to add Nasdaq and NYSE full depth data, with the stocks chosen by a written rule.

## What Step 0 doesn't show

- Whether the cost of latency is big enough to measure above the noise. Thin books mean few fills.
- More than one venue, or more than two days. Both days are now build days and won't be test days.
- Exact tick sizes. I inferred them from the prices seen that day.
- The order of events in git. I wrote the rules before running anything, but committed them afterwards.

## Rerunning Step 0

From this folder, `make env` builds the 01 environment (Python 3.12<!--nc-->, pandas 3.1.1<!--nc-->, numpy 2.5.4<!--nc-->, pinned in 01's lock file). `make step0 DAY=2026-10-01` downloads every symbol's free Tardis file for that day and rebuilds the table, which takes a while. `make summary DAY=2026-10-01` rebuilds the summary from the committed per symbol table. Nothing in Step 0 is random, so there's no seed to set. `make verify` checks the numbers on this page against the results files.

## Checking the model before testing it

Before taking the closed form to real books I rederived it and simulated the model it comes from, with the paper's Goldman Sachs parameters. The algebra matches the paper at every step I redid but one small bound in Section 4.3 whose conclusion still holds, and the closed form tracks the exact cost of their model well at short delays, 1.95%<!--c:mc.cor1.1ms--> against 1.87%<!--c:mc.dp.1ms--> at 1 ms. I also simulated Almgren's objection, that repricing only at fixed times costs about as much as latency. In his version it costs about 0.84<!--c:mc.d1l.0_05ms--> of the latency cost at the shortest delays. A replay with a fixed delay can't tell those two apart, so the preregistration has to say which one it measures. Details in [model-check](model-check/README.md).

## Next

The literature review is closed, and no direct test of the closed form on order books turned up in my search. The model check is done (above). Next is a preregistration with the symbol rule, the tests and what would count as a failure.

The equity data is chosen. I'm buying Nasdaq and NYSE full depth order book data from Databento by the request, priced before each download, rather than on a monthly plan. More Nasdaq days may come from a course data set if I get permission to use them.
