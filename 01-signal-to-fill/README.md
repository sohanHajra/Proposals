# 01 · From Signal to Fill

> When market conditions are similar, do orders that take longer to reach an outcome receive worse prices or fill less often?

| | |
|---|---|
| Status | 🟢 Report released 2026-11-22. Test days and breadth days run once on 2026-11-20. The central result is a taker acting on book imbalance, who pays 0.52<!--c:td1101.sig.S500--> to 0.66<!--c:td1001.sig.S500--> bps by 500 ms on the test days, an upper end. It wasn't a registered primary test. The primary tests, H1 and H2, used random decisions, and they are null on both test days under every cancellation rule. By design they could hardly be anything else. I caught that on 2026-11-18, after the preregistration and before any test day, so I read them as a negative control showing the replay doesn't invent a cost. H4 on the Nasdaq day is null too |
| Preregistration | [PREREGISTRATION.md](PREREGISTRATION.md) |
| Proposal | [PROPOSAL.md](PROPOSAL.md) |
| Literature review | [LITERATURE_REVIEW.md](LITERATURE_REVIEW.md) |
| Lab notebook | [LAB_NOTEBOOK.md](LAB_NOTEBOOK.md) |
| Reproduce | `make reproduce` for the dev day work, see [below](#reproducing) for the test days |
| Test day run | `make run_day DAY=2026-10-01` |
| Figures | `make figures` |
| Follow ups | [01.b Signal Cost Confirm](../01b-signal-cost-confirm/) checked C1 and C2 on twelve held out past days. [01.c Signal Cost Forward](../01c-signal-cost-forward/) checks C1 on days after its rules were written |

*Updated 2026-12-27. I added one line to the limits, next to the race limit, citing a self published note on one E-mini session for how much happens inside 1 ms. No number changed.*

*Updated 2026-12-21. I added Osiecki (2026) next to Albers et al. and to the limits, since it measures the cost of a late signal on a venue that follows Binance. No number changed.*

*Updated 2026-12-03. I rewrote the status line and the start of the results after rereading the headlines against the results, so the signal result comes first and the random decision tests read as what they turned out to be. No number changed.*

## From proposal to experiment
This part isn't in the proposal, which I've kept as written. Public data has no decision timestamps for anyone's orders, so I split the question in two.
1. **Counterfactual replay (simulated):** Take a decision moment from real Binance USD-M BTCUSDT data and replay *the same* decision at several injected delays. Market conditions are identical across delays by construction.
2. **Real order lifecycles (observational):** LOBSTER's Nasdaq message files carry order IDs, so the third stage (acknowledgement to fill or cancel) is observable for real orders, though decision time is not.

Almost all of this is delay I impose on historical data. The only real timing I have is one path from my machine to a broker's paper venue, and nothing for decision to send. That latency costs takers is already known from live trading on Binance and Bybit (Albers et al. 2025, in the [literature review](LITERATURE_REVIEW.md)). What a late Binance signal costs a maker resting on Kraken Futures, a venue that follows Binance, is measured by Osiecki (2026, [library note](../library/osiecki-2026-latency-cliff.md)). What 01 adds, at most, is a paired replay on public data that anyone can rerun, of the shortfall a signal driven taker pays across a delay grid, with the queue uncertainty for passive orders shown as a range over three cancellation rules.

The full design and its pass and fail rules are in [PREREGISTRATION.md](PREREGISTRATION.md). Each test day and breadth day runs once with `python -m s2f.run_test_day DATE`. It takes the date and nothing else, refuses any date that isn't registered, and won't run a day whose outputs already exist. Everything that went wrong is in [LAB_NOTEBOOK.md](LAB_NOTEBOOK.md).

## The three stages of delay

```mermaid
sequenceDiagram
    participant S as Strategy
    participant X as Exchange
    participant B as Order book
    Note over S: decision (mid observed)
    S->>X: send order
    Note over S,X: stages 1 and 2, decision → ack<br/>(software + network)
    X->>B: acknowledged, rests in queue
    Note over X,B: stage 3, ack → fill or cancel<br/>(market, not software)
    B-->>S: fill or cancel
```

## Data
| Source | What | Limits |
|---|---|---|
| [Tardis.dev](https://docs.tardis.dev/downloadable-csv-files) free first of month CSVs | Binance USD-M BTCUSDT top of book, five level snapshots, trades. Dev day 2026-09-01. Test days 2026-10-01 and 2026-11-01 (locked until the preregistration was committed). Breadth days on the first of each month from 2026-03-01 to 2026-08-01, registered under Deviations before any was downloaded | One free day a month; millisecond exchange timestamps; no order IDs |
| [LOBSTER samples](https://php.lobsterdata.com/info/DataSamples.php) | Nasdaq AAPL, AMZN, GOOG, INTC, MSFT on 2012-06-21, 10 levels, with order IDs | One old day. No decision timestamps. Only INTC and MSFT have a one tick spread most of the time. Messages outside the 10 level window are missing |

**Getting the data:** Raw files aren't redistributed here. `make data` downloads the dev day from Tardis's free first of month CSVs and the LOBSTER samples, and `python -m s2f.get_data test` and `python -m s2f.get_data breadth` fetch the test and breadth days from the same free Tardis files. 01 keeps no checksum manifest, so a fresh download relies on those files not changing. I added checksums from 01.b on.

## Limits (what this cannot show)
- Decision to send latency is injected in simulation, not observed. No public data has decision timestamps.
- Exchange timestamps are in whole milliseconds, so nothing below 1 ms is resolvable.
- The simulator assumes my order does not move the market, and queue position is modelled, not seen.
- Inside one book update the passive engine nets additions and cancellations into one change, instead of applying trades, then cancellations, then additions as first written.
- The simulated order never races other traders for the same liquidity in the same millisecond. For signal decisions that makes the 1 ms baseline too kind, so their delay cost is an upper end. How far below 1 ms the fastest traders work is shown, for one session of the E-mini S&P 500 future on CME, by a self published note that isn't peer reviewed. 14%<!--nc--> of cancelled orders there went within 1 ms, and 51%<!--nc--> of market orders in US hours came within 1 ms of the one before (Bhandare 2026, [library note](../library/bhandare-2026-inside-e-mini-order-book.md)). That's another market and one day, so it only says a 1 ms baseline isn't fast, not by how much here.
- Nine crypto days (one dev, two test, six breadth) and one 2012 equity day. Enough to knock a claim down, not to show it holds generally.
- The free crypto days are all the first of a month, three of them weekends, so any month start effect is baked in and news days are not covered.
- One venue and one instrument. Nothing here says how another exchange or another queue would behave. On Kraken Futures the value of a Binance signal is half gone at a feed latency between 62<!--nc--> and 69<!--nc--> ms for each of the thirteen<!--nc--> contracts with thirty<!--nc--> days of data, a cliff the paper reads as one shared transmission path from Tokyo (Osiecki 2026). So the smooth curve here is for Binance, which that paper finds leads, and shouldn't be read as the shape on other venues.
- The first start on 2026-10-01 hit the 20<!--nc--> minute job limit on the remote worker I run it on, so I reran the day from scratch in fixed stages split by step. Only the dev day dry run checks that stages and one process agree.
- Fees are the base tier read on 2026-11-19 and frozen in the code for the test day runs, not read again on the day. An active trader pays less.
- The decision to acknowledgement time was measured on a broker's paper venue over the internet, not on Binance and not colocated.
- A positive result would still not prove faster routing improves trading performance.

## Results
The report is [FINAL_REPORT.md](FINAL_REPORT.md). In short, it finds the following.
- The central result is a secondary one, since it wasn't a registered primary test. A taker acting on top of book imbalance loses roughly half to three quarters of a bp by 500 ms on every one of the eight days. That is an upper end, since the replay has no race and at 1 ms the touch is smaller than the order on 35%<!--c:td1101.sig.flagtop1--> to 47%<!--c:td1001.sig.flagtop1--> of these decisions on the test days. It is execution shortfall, what acting late on a signal costs. I haven't tested whether the signal itself makes money, and the 5<!--nc--> bps base taker fee is several times this cost.
- H1 and H2, the two registered primary tests, are null on both test days, and H2 is null under front, random and back cancellation. Random decisions that reprice on arrival have close to zero expected latency cost by construction (Deviation of 2026-11-18). I should have seen that before registering them. So these nulls can't tell whether latency matters, and I read them as a negative control showing the replay doesn't invent a cost. Random decisions lose almost nothing. Their H1 interval sits above zero on one day of the eight, and the slope there is tiny.
- H1b holds by its rule but is partly mechanical. H2b, H2c and H3 are not supported. H2c points the other way on decisions that fill at both delays, while the registered comparison of all fills covers zero everywhere.
- H4, on real Nasdaq order lifecycles from 2012-06-21, is null by its registered rule. The link between rest time and markout loses its sign once controls go in.
- H5, exploratory because I wrote it after the dev look, is not supported. Its cost falls with delay, which comes from orders that can trade on arrival getting a free option in a replay with no race.
- The six breadth days back the test days up. They do not change any verdict, which comes from the test days alone.
- Orders sent to a broker's paper crypto venue were acknowledged in a median 255.9<!--c:latency.p50--> ms, 90th percentile 283.3<!--c:latency.p90--> ms and 99th 360.0<!--c:latency.p99--> ms, over 200<!--c:latency.orders--> orders. That is a different venue, used only to mark one real retail setup on the delay grid.

The figures are drawn only from files in `results/` by `python -m s2f.figures` and land in [figures/](figures/).

![Mean top of book shortfall by delay for random and signal decisions on each of the eight days](figures/fig1_cost_by_delay.png)

![Fill probability and fixed price cost by delay under each cancellation rule](figures/fig2_passive_by_rule.png)

More figures, the eight day table and the placebos, are in the report.

## Reproducing
`make env` builds the pinned environment (Python 3.12, `requirements.lock`) and `make data` downloads the dev day and the LOBSTER samples. `make reproduce` then reruns every dev day analysis, the LOBSTER part, the figures and `make verify`. Seeds are fixed in the code, and the figures come out byte for byte the same.

It does not redo the test days or the breadth days. Their data comes from `python -m s2f.get_data test` and `python -m s2f.get_data breadth`, and each day ran once through `python -m s2f.run_test_day DATE`, which refuses to run a day whose outputs already exist. To rerun one from a clone you have to move that day's committed results out of `results/` first and compare by hand. `make dry_run` does that comparison for the dev day only, and I haven't regenerated the test day files to check them. The broker latency number was a live measurement on 2026-11-19 and can't be rerun to the same values.
