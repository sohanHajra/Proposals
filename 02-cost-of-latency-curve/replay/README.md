# Replay

The pieces of the 02 replay as they get built. So far there's the book and a probe that times it.

- `book.py` rebuilds one symbol day's book from level updates, with prices as tick indices in a dense array per side. Trades are merged in by timestamp.
- `tardis.py` reads Tardis incremental_book_L2 and trades files in chunks, so a day is never held in memory whole.
- `cs_stream.py` reads CryptoStruct BTCUSDT files into the same chunks. It's only there to size a heavy day.
- `probe_l2.py` times one symbol day and records its peak memory, then writes [results/probe](../results/probe) with an estimate for the whole run.

`python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt`, then `.venv/bin/python -m pytest -q tests`.

Still to come are the queues, the arrival rule, the horizon and the runner that refuses a day whose results already exist.
