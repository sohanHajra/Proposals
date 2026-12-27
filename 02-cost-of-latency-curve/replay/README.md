# Replay

The pieces of the 02 replay as they get built. So far there's the book, the loaders, the build day measures and a probe that times a day.

- `book.py` rebuilds one symbol day's book from level updates, with prices as tick indices in a dense array per side. Trades are merged in by timestamp.
- `tardis.py` reads Tardis incremental_book_L2 and trades files in chunks, so a day is never held in memory whole. `register` hashes a day's files for a list of symbols and adds their rows to [the manifest](../data/MANIFEST.md); `stream_day` then hands them over one symbol at a time, and refuses any file whose size and hash aren't in the manifest as committed.
- `measures.py` has σ, μ and the mid changes per window. μ counts taker orders. The trades files hold single fills, so fills with the same exchange timestamp and side are merged into one order.
- `symbol_draw.py` is the crypto symbol draw from the Step 0 tables.
- `tick_inputs.py` counts λ, the mid changes over a build day from the same mid as σ, records how big they are in half ticks, and puts the tick model's LC beside the Brownian LC at the six delays ([results/tick](../results/tick)). It uses the solver, so it needs `../solver` next to it.
- `queues.py` keeps my place in the queue under the front, random and back cancel rules, the same arithmetic as 01's passive leg. One test replays 500<!--nc--> random paths through both and needs identical fills; it needs 01's packages (`../../01-signal-to-fill/.venv/bin/python -m pytest tests/test_queues.py`) and is skipped otherwise.
- `cs_stream.py` reads CryptoStruct BTCUSDT files into the same chunks. It's only there to size a heavy day.
- `probe_l2.py` times one symbol day and records its peak memory, then writes [results/probe](../results/probe) with an estimate for the whole run.

`python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt`. The lock includes the Databento client (0.94.0) for the equity loaders still to come; nothing here calls it yet. Then run `.venv/bin/python -m pytest -q tests`.

Still to come are the queues, the arrival rule, the horizon and the runner that refuses a day whose results already exist.
