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

Still to come is the runner for real days.
