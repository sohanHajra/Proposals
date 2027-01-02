# Replay

The pieces of the 02 replay as they get built. So far there's the book, the loaders, the build day measures and a probe that times a day.

- `book.py` rebuilds one symbol day's book from level updates, with prices as tick indices in a dense array per side. Trades are merged in by timestamp.
- `tardis.py` reads Tardis incremental_book_L2 and trades files in chunks, so a day is never held in memory whole. `register` hashes a day's files for a list of symbols and adds their rows to [the manifest](../data/MANIFEST.md); `stream_day` then hands them over one symbol at a time, and refuses any file whose size and hash aren't in the manifest as committed.
- `measures.py` has σ, μ and the mid changes per window. μ counts taker orders. The trades files hold single fills, so fills with the same exchange timestamp and side are merged into one order.
- `symbol_draw.py` is the crypto symbol draw from the Step 0 tables.
- `tick_inputs.py` counts λ, the mid changes over a build day from the same mid as σ, records how big they are in half ticks, and puts the tick model's LC beside the Brownian LC at the six delays. It uses the solver, so it needs `../solver` next to it. Since 2026-12-28 it runs the path slot model unless `--slots net` or `--slots both` is given ([results/tick_v2](../results/tick_v2)); [results/tick](../results/tick) is the first run, on net.
- `build_draw.py` makes the build day inputs for every drawn symbol, streamed one at a time, with Binance's listed tick, and keeps the day's jump law ([results/build_inputs_v4](../results/build_inputs_v4), counts in its summary.json from `summarize_v4.py`). `tick_draw.py` reads those files and puts path and net side by side ([results/tick_draw](../results/tick_draw)).
- `queues.py` keeps my place in the queue under the front, random and back cancel rules, the same arithmetic as 01's passive leg. One test replays 500<!--nc--> random paths through both and needs identical fills; it needs 01's packages (`../../01-signal-to-fill/.venv/bin/python -m pytest tests/test_queues.py`) and is skipped otherwise.
- `cs_stream.py` reads CryptoStruct BTCUSDT files into the same chunks. It's only there to size a heavy day.
- `probe_l2.py` times one symbol day and records its peak memory, then writes [results/probe](../results/probe) with an estimate for the whole run.

`python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt`. The lock includes the Databento client (0.94.0) for the equity loaders still to come; nothing here calls it yet. Then run `.venv/bin/python -m pytest -q tests`.

- `engine.py` is the replay in plain Python, written to be read, with its rules in [ENGINE.md](ENGINE.md). `fast_engine.py` is the same replay compiled with numba for whole days, fed in chunks that never split a timestamp. [tests/test_fast_engine.py](tests/test_fast_engine.py) needs the two to give identical values on books simulated from the model at all six delays and on ten real minutes of BTCUSDT, and `time_fast.py` times both on two real windows and the compiled one on a whole day.
- `model_books.py` simulates books from Moallemi and Sağlam's Section 3 model for the [recovery test](RECOVERY_TEST.md). `episode_arrays` is the same episode built with numpy, checked against the loop.

- `recovery.py` runs the recovery test one point and delay at a time and applies its pass rule ([results](../results/recovery/)). The per episode values stay outside git and rebuild from the seeds.
- `dropped_check.py` measures how near the touch each level update the book drops comes, for every drawn symbol day ([results](../results/dropped/)).

- The trader who reprices every Δt with no delay is `Setting("reprice", Δt)` in both engines. The draft says each order lands at once but not at what price, so I use the zero latency trader's price, bid plus δ rounded down to the tick, read at t0 + kΔt and placed at that moment. That is the policy the model check's D0 arm used. Between repricings the order stays put, so a rising bid can trade through it and a falling bid leaves it out of reach. A new price joins the back of its queue and the same price keeps its place. It never lands marketable, so the arrival rule doesn't touch it, and whatever is unsold at T walks the bids as for the zero latency trader. Its LC is taken against V(0) under the same queue and fill rule. On books simulated from the model the bid only moves on the Δt grid, so this trader matches the zero latency one episode for episode ([tests/test_reprice.py](tests/test_reprice.py)), the model check's D0 result with the Poisson chance. The 0.84 in the model check came from Almgren's version with a shaded price picked on a grid, which this arm doesn't try to copy.

- `units.py` fixes the unit for every drawn symbol day before any replay, written to [results/replay](../results/replay/) as `units_DAY.json`. The mid is the touch once every row of the level 2 file's first timestamp is in, the opening snapshot just after 00:00 UTC and, on some files, updates that share its timestamp. minQty and stepSize come from LOT_SIZE, the filter for limit orders (MARKET_LOT_SIZE gives the same minQty on every drawn contract), and the rounding is done in decimals so a step of 0.001 stays exact.
- `real_day.py` is the runner for real days. For one symbol day it solves the rule A premia at the six delays from that day's σ, δ and μ in build_inputs_v4, reads the unit from the units file (and stops if the opening mid it sees differs), and replays all 2,880<!--nc--> episodes with the compiled engine under 115<!--nc--> settings. They are cross, zero latency, the delayed trader (three queues, walk the book and fill at limit) and the repricing arm, each under trades only fills and again with bid_through. Each symbol day runs in its own process, two at a time, and the runner refuses to start if any file it would write exists or the code has uncommitted changes. [tests/test_real_day.py](tests/test_real_day.py) checks the unit rule and that on the recovery test's simulated books it gives the recovery values episode for episode.

Choices the engine notes leave open, made before the first real run.

- The replay trader prices with Section 3 counting only. The model LC is written under both countings, since the draft puts Figure 6 beside every model value, not beside every replay.
- The first episode starts at 00:00:00.000, before the opening snapshot lands, so it finds no book and is skipped on every symbol day.
- LC uses the episodes where cross, zero latency and the trader all have a value, with V(0) under the same queue and fill rule.
- ENGINE.md says the results file holds every episode's value. I keep each day's values and full premia in data/replay_values outside git instead, as with the recovery values, since they rebuild exactly from the committed code and data files (about 21<!--nc--> MB compressed for the 120<!--nc--> build symbol days). Each results file keeps their SHA256, the means, LCs, counts and a summary of the premia.
- The random queue's draws are seeded by setting index, as in the engine, so they differ from the recovery run's. Front and back don't draw.

- `summarize_replay.py` puts the counts, timings and medians of every results file in one summary.

- `diag_kernel.py` is the compiled engine with counters added, for the zero latency trader and the delayed trader under front, walk the book, trades only fills. `diag_1ms.py` runs the ten 1<!--nc--> ms checks from [STRESS_TESTS.md](../STRESS_TESTS.md) with it, and stops on any symbol day where its values differ from the stored replay values. `diag_snap.py` counts how many timestamps each snapshot spans. Results in [results/diag_1ms](../results/diag_1ms/).

Still to come are the equity loaders. The bootstrap ran on 2027-01-01, below.

## Decided 2026-12-31 after the 1 ms checks

Two rules chosen after the ten checks in [STRESS_TESTS.md](../STRESS_TESTS.md) (b089c0b) and before any replay under either. Both are departures from ENGINE.md, which stays as written.

**A. Same price resend.** ENGINE.md says the zero latency trader's same price keeps its place, and this README says the same for the repricing arm. For the delayed trader ENGINE.md only says each landing replaces the order before it. In engine.py `Run.land` clears the order and `Run.rest` reads the displayed size again, and the landing branch of `run_chunk` in fast_engine.py does the same, so a landing at an unchanged price goes to the back of the queue. At 1<!--nc--> ms that happened 6702<!--nc--> times an episode on the median build day (check 2).

- Primary, rule (i). When a delayed trader's landing has the same limit price as its resting order, nothing is sent, and the order keeps its place in the queue and what is left of it, as the zero latency trader's does. The trader knows what it last sent, so this needs nothing it doesn't know. A marketable landing, a pull (+∞) and a market order (−∞) work as before.
- Beside it, rule (ii), the old one. Every landing is a cancel and a new order at the back of the queue. It stays selectable as `Setting(..., resend="reset")` and is reported beside the primary in every table.
- Why (i). Moallemi and Sağlam's model has no queue, so the paper doesn't decide it. Rule (i) treats every trader the same way, which is the third condition for a fix in STRESS_TESTS.md. It was chosen before any replay under it, and it is never to be argued for by which way LC moves.

**B. A drop followed by its matching trade.** Check 4 paired 2457729<!--c:dg.c4.m--> buy trades with a drop in the displayed ask at the trade's price within 10<!--nc--> ms of exchange time, either side. In 550851<!--c:dg.c4.ldb--> of those pairs the drop arrives by local time before the trade, so the queue ahead shrinks twice for one fill, once as a cancel and once as the trade. Those pairs didn't need the drop and the trade to be the same size. Of all the matched pairs, 240819<!--c:dg.c4.eq--> had equal sizes. A real fix needs order ids, which the free Tardis Binance files don't carry.

- Primary unchanged. The double count is a stated limit.
- One sensitivity. When a drop in the ask size at the resting order's price is followed within W ms, by local time, by a buy trade at that price whose size matches the drop, the shrink counts once. The trade doesn't eat the queue ahead again for the part the drop already took from it. W is 1<!--nc--> ms and 10<!--nc--> ms, fixed here before any run. It is `Setting(..., dedupe_ms=1)` or `dedupe_ms=10`, off by default, and it is reported beside the primary, never as the primary.
- How the engines apply it. The trade acts as a trade of its size less what the drop took from the queue ahead, so the fill and the queue ahead come out as if the trade alone had happened, and one trade uses a drop once.
- Three details, set with the code on 2026-12-31 before any run under B. Only the latest drop at the order's price is remembered. Sizes match within one part in a billion of the drop, or within 1e-9<!--nc--> when the drop is smaller than one unit. A new order starts with nothing remembered.
- Limit, with a dated plan. The equity arm's Databento MBO data carries order ids, so the double count can be checked directly on the first equity build day, 2027-01-02 to 01-05.

**How the rules are run.** The 120<!--nc--> build symbol days are replayed once under these rules into a new folder, [results/replay_v2](../results/replay_v2/), with per episode values in data/replay_values_v2 outside git and their SHA256 in each results file. results/replay stays as it is. The numbers are reported whichever way LC moves, movement toward the model isn't read as confirmation, and a gap that stays is written up as a finding or a limit. The settings list goes here before the run.

**Recovery test.** Rule (i) becomes the delayed trader's default in recovery.py too. Before anything else I work out from the code and the simulated books whether it can change any recovery episode. If it provably can't, the reason and a check on a few seeds go here. If it can, the recovery test isn't run again without Sohan's go.

**Settings for the one replay, written before it runs.** `real_day.py --v2`, 229<!--nc--> settings per symbol day, in this order so the first 115<!--nc--> keep the random queue seeds of the earlier run.

- The 115<!--nc--> settings of results/replay, with the delayed trader under rule (i). Cross, zero latency under three queues, the delayed trader at six delays under three queues, walk the book and fill at limit, and the repricing arm at six delays under three queues, each under trades only fills and again with bid_through.
- Rule (ii) beside it, `resend="reset"`, for every one of the 72<!--nc--> delayed settings above.
- The B sensitivity at W of 1<!--nc--> and 10<!--nc--> ms, for the zero latency trader under three queues and the delayed trader (rule i) at six delays under three queues, walk the book and trades only fills, 42<!--nc--> settings.

No trim. The earlier run took 2,939<!--nc--> CPU seconds for 115<!--nc--> settings, most of it in the delayed trader, and this list has two and a half times as many delayed settings, so about two hours of CPU and about an hour of wall time two at a time. Each file also keeps four counters per setting, same price landings that end with an order resting, fills at the order's own price, fills from a trade above it, and dedupes. [summarize_replay_v2.py](summarize_replay_v2.py) builds the summary.

## Set after a look on 2026-12-30

Three rules for reading the replay, decided with Sohan after looking at build day results and written here on 2027-01-01, before the lock. The first two were agreed on 2026-12-30 (STRESS_TESTS.md, b and d). None of them changes the engine, a setting or a result.

**Zero tick days.** Floor rounding of the premium stays. A symbol day is flagged at a delay when any priced decision there has a premium that rounds down to zero ticks, so that the delayed trader prices at the bid and a landing can sell at once. Flagged days are counted and reported with their LC, and nothing about them is corrected. At 1<!--nc--> ms that is 17<!--c:dg.c6.d1--> of the 120<!--nc--> build symbol days (check 6). An earlier count gave 10<!--c:rp.zeroprem.1--> days, and the two measure different things. On 10<!--c:rp.zeroprem.1--> days every priced 1<!--nc--> ms decision rounds to zero ticks, which on these days is the same as the first decision of the horizon doing so, the count summarize_replay.py writes. On 17<!--c:dg.c6.d1--> days at least one does. The flag takes the wider count and the narrower one is reported beside it. Check 1's 17<!--c:dg.c1.all1--> days where every decision sits below the zero latency price is a third quantity, a different set of days of the same size.

**Days where V(0) isn't above V(cross).** On these days LC has no positive denominator, so they stay out of the LC ratio and get their own count, 45<!--c:r2.k.v0.front--> under front and 48<!--c:r2.k.v0.back--> under random and back on the build days. On every symbol day, those and the rest, the raw value gaps V(0) minus V(cross) and V(0) minus V(Δt) are reported in ticks, outside the ratio. Leaving those days out makes the ratio speak only for days where quoting pays, which is why the tick gaps over the whole sample go beside it.

**Keep and reset.** Rule (i), keep, was chosen after the 1<!--nc--> ms checks, a look at the build days on 2026-12-31, for its mechanism and before the replay that measured its LC. Rule (ii), reset, is reported beside it in every table.

## Bootstrap, written 2027-01-01 before the run

`bootstrap_v2.py` is the noise floor from the preregistration draft, run on [results/replay_v2](../results/replay_v2/), the replay that stands after the 2026-12-31 rules. It writes to a new folder, results/bootstrap_v2, and refuses to start if that folder exists or replay/ has uncommitted changes.

- Draws. 500<!--nc--> draws with seed 20261128<!--nc-->, one numpy generator, draws in order and symbol days in file name order inside each draw. Before any draw it checks every values file in data/replay_values_v2 against the SHA256 in its results file, recomputes every stored LC and V(0) minus V(cross) from the values, and stops on any difference.
- What is resampled. Within each symbol day all 2,880<!--nc--> episode slots are drawn with replacement, the same draw for every setting, and the day's LC is computed as in real_day.py, over the episodes where cross, zero latency and the trader all have a value. Front queue, walk the book, trades only fills, at all six delays, under rule (i) keep, the primary, and rule (ii) reset beside it.
- What it reports. The SE of measured LC for every symbol day and delay, the standard deviation over the draws, against model LC, with the count of days where model LC is below twice the SE. The median LC over the 75<!--c:r2.kept--> days kept in the full sample, taken in every draw, with its 2.5<!--nc--> and 97.5<!--nc--> percentiles as a 95<!--nc-->% interval. The kept set stays those days in every draw. How many draws turn a kept day's V(0) to at or below V(cross), or an excluded day's to above it, is reported beside it.

**Reading rule, agreed with Sohan on 2027-01-01 before the run.** It reads the interval on the keep median at 1<!--nc--> ms, -0.009<!--c:r2.k.1.front-->, and at 10<!--nc--> ms, -0.0001<!--c:r2.k.10.front-->.

- a. The interval contains 0<!--nc-->. The median can't be told apart from zero at the build days' episode noise and is reported as at zero within noise. If the interval leaves out the model median, 0.024<!--c:r2.model.1--> at 1<!--nc--> ms and 0.065<!--c:r2.model.10--> at 10<!--nc--> ms, it still sits below the model.
- b. The interval is wholly below 0<!--nc-->. The negative median is a real feature of this replay on the build days. It stays an open finding and goes in the limits, with no fix and no rule change.
- c. The interval is wholly above 0<!--nc-->. It is reported as such, with no new reading of the point estimate.
- d. Whether the interval contains the model median is reported in every case. Nothing in a to d changes a rule, the kept set, a setting or the replay, and nothing is run again. These are build days only, so this says how noisy the replay is and doesn't test the model.
- What follows. Under a, one BACKLOG line and no further look. Under b, at most one bounded exploratory look, only with Sohan's go, with its rule and stop point written here first. Under c, nothing further.
- Added 2027-01-01, after the run. The keep interval at 1<!--nc--> ms came out as -0.028<!--c:bs.k.1.lo--> to 0<!--c:bs.k.1.hi-->, with its upper end exactly on zero, and the rule above didn't say in advance whether an end equal to 0<!--nc--> counts as inside. Sohan read it as wholly below zero, which makes it case b. That is the reading that counts against the replay, and it was taken after seeing the result. 10<!--nc--> ms stays case a. The rule text above is unchanged.

## Exploratory look at negative LC at 1 ms, written 2027-01-01 before the run

Under case b the keep median at 1<!--nc--> ms is a real feature of this replay on the build days, with no fix. This look describes where it sits. It is exploratory and runs once. [explore_neg_lc_v2.py](explore_neg_lc_v2.py) reads only results/replay_v2 and the per episode values in data/replay_values_v2, after checking every values file against its SHA256, and writes to a new folder, results/explore_neg_lc_v2. No engine code, rule, setting or kept day changes, and nothing is run again.

- Scope. The 75<!--c:r2.kept--> kept days, front queue, walk the book, trades only fills, rule (i) keep with rule (ii) reset beside it, at 1<!--nc--> ms with 10<!--nc--> ms beside.
- What it reports, as counts, medians and quartiles across days. (i) Fills at own price and fills from above per kept day, for the delayed trader under keep and reset and for the zero latency trader. (ii) V(0) minus V(Δt) in ticks per day, over the episodes LC uses, and how many days are negative, zero or positive. (iii) Whether the days with a negative 1<!--nc--> ms keep gap sit in the 6<!--nc--> kept days flagged zero tick at 1<!--nc--> ms, in one build date, or in the days with few fills, at or below the kept day median of zero latency fills. (iv) On those days, whether own price fills above the zero latency count or fewer fills from above than zero latency carry the gap, with the mean floored premium in ticks against δ in ticks beside it, since a fill's price sets its value.
- What would count as an explanation of the sign. A feature accounts for it if at least two thirds of the negative days have it and its share there is at least 20<!--nc--> points above its share on the other kept days. Anything short of that leaves the sign unexplained. Even a feature that passes is a description of build days, not a cause shown.
- Stop point. One run, no follow up runs and no measures added after seeing the output. Nothing it shows changes a rule, the kept set, a setting or the replay before the lock. What stays unexplained goes in the limits.
