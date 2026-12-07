# 01.c build day checks, 2026-09-01

Run 2026-12-03, about 16:45 to 17:05 CST, on the dev day only. No forward day exists yet and no test data was bought or downloaded. The build day is read from 01.b's converted CryptoStruct files, the same files 01.b's own build result came from.

## Commands
From this folder (in the repo it will be `01c-signal-cost-forward/`), with the 01 Python setup.

    export PYTHONPATH=src S2FC_DATA=../01b-signal-cost-confirm/data   # S2FC_DATA is allowed on 2026-09-01 only
    python -m pytest -q tests                                          # 38 passed (40 after 2026-12-06)
    python -m s2fc.run cryptostruct BTCUSDT 2026-09-01 next            # book_check
    python -m s2fc.run cryptostruct BTCUSDT 2026-09-01 next            # c1
    python -m s2fc.run cryptostruct BTCUSDT 2026-09-01 next            # buckets
    python -m s2fc.run cryptostruct BTCUSDT 2026-09-01 next            # markout
    python -m s2fc.identity
    python -m s2fc.power

In the drafting folder the repo sits at ../../Proposals, so S2FC_DATA was the absolute path to Proposals/01b-signal-cost-confirm/data and Python was Proposals/01-signal-to-fill/.venv/bin/python. Each unit ran once.

## Identity check
C1 through the 01.c runner against 01.b's stored build result, `v0.1-signal-cost-confirm:01b-signal-cost-confirm/results/build/cryptostruct_BTCUSDT_2026-09-01/c1.json`.

| | 01.b stored | 01.c runner |
|---|---|---|
| Signal decisions | 16794 | 16794 |
| Dropped by the start of data rule | | 0 |
| Walk slope, bps per log ms | 0.10279234753476597 | 0.10279234753476597 |
| Slope interval | 0.099945931861549 to 0.10559181256976256 | the same |
| Mean walk ΔS(500 ms), bps | 0.6244350997775501 | 0.6244350997775501 |
| ΔS(500 ms) interval | 0.6067474633259757 to 0.6414768240224437 | the same |
| Threshold | 0.9863019382810347 | 0.9863019382810347 |
| Feed gaps over 1 s | 2 | 2 |

All 122 numbers under C1 are equal as stored (race rule, tie flip, fees, 15 minute blocks, placebo, drift and arrival split and the by delay means included), so the result is identical. Written to `results/build/identity_2026-09-01.json`.

## Frozen code checks (written into every unit file)
- 01 code against `v0.1-signal-to-fill`, compared as code with docstrings and comments taken out, is the same. Text differs only in `s2f/replay.py`, the docstring fix in bd3a4f8.
- `src/s2fc` against 01.b's `src/s2fb` at `v0.1-signal-cost-confirm`, bytes with s2fb replaced by s2fc, differs in exactly days.py, guard.py, paths.py, run.py, verdict.py. New files buckets.py, frozen.py, identity.py, markout.py, power.py, rules.py, unfilled.py. Nothing missing. The copied modules 01.c never calls (bybit, crosscheck, explore_back_widen, placebo_calibration, secondary_tally, test_checks) are kept so the copy matches the tag file for file.

## The rest of the build day, seen before the lock
These are on the dev day, which every earlier study has already opened. They show the code working and are written into the preregistration as seen.

The book check found 36,927,599 top of book rows and 2,028,956 five level rows, none crossed or locked.

Next to C1
| | Slope | Interval | ΔS(500 ms) |
|---|---|---|---|
| C1 as 01.b | 0.1028 | 0.0999 to 0.1056 | 0.624 |
| Five level width penalty | 0.0983 | 0.0956 to 0.1010 | 0.601 |
| Full fills only (6,655 of 16,794 decisions, 39.6%) | 0.0501 | 0.0474 to 0.0528 | 0.323 |

Share five levels can't fill, by delay 1, 2, 5, 10, 25, 50, 100, 250 and 500 ms, is 40.1%, 37.2%, 31.1%, 25.1%, 13.7%, 5.9%, 2.6%, 0.8%, 0.5%. The width penalty baseline gives C1's walk exactly (checked in the unit).

Buckets
| Bucket | Decisions | Slope | Interval | ΔS(500 ms) | Five levels short at 1 ms |
|---|---|---|---|---|---|
| Weak | 33,799 | 0.0400 | 0.0378 to 0.0423 | 0.257 | 2.9% |
| Medium | 20,899 | 0.0694 | 0.0666 to 0.0722 | 0.426 | 8.9% |
| Strong (C1) | 16,794 | 0.1028 | 0.0999 to 0.1056 | 0.624 | 40.1% |

Markout, all 16,794 decisions kept at every horizon, bps
| Delay, horizon | Gross | Gross interval | Net |
|---|---|---|---|
| 1 ms, 1 s | 0.693 | 0.673 to 0.711 | −9.307 |
| 1 ms, 10 s | 0.962 | 0.915 to 1.014 | −9.038 |
| 1 ms, 60 s | 1.100 | 0.966 to 1.251 | −8.900 |
| 500 ms, 1 s | 0.108 | 0.096 to 0.120 | −9.892 |
| 500 ms, 10 s | 0.344 | 0.296 to 0.397 | −9.656 |
| 500 ms, 60 s | 0.478 | 0.342 to 0.632 | −9.522 |

I reran the power simulation with `python -m s2fc.power` on the twelve 01.b slopes under 01.b's pricing, which is still the primary, and got the same table as before (8 days give 1.00, 1.00, 0.98, 0.52, 0.04, 0.00 at 0.0935, 0.070, 0.055, 0.047, 0.040, 0). With exactly 7 days and no miss allowed it gives 1.00, 1.00, 0.97, 0.52 at 0.0935, 0.070, 0.055, 0.047.

## Code and data state
- Proposals HEAD bd3a4f8b751d8a47fd9ed2b133db1a85d9e668dc, working tree clean.
- Python 3.12.16, numpy 2.5.4, polars 2.1.0, pyarrow 26.0.1.

SHA256
| File | SHA256 |
|---|---|
| 01b data/derived/cryptostruct/2026-09-01_BTCUSDT_ticker.parquet | 7a872e8b31ff4fcb65ffd2591ff1ea727534066da840dd94d503eae923a337b1 |
| 01b data/derived/cryptostruct/2026-09-01_BTCUSDT_trades.parquet | 0a7b71014ca73c6562c70c984047a9657530a15a7d8e00f4de728ed7c5c66071 |
| 01b data/derived/cryptostruct/2026-09-01_BTCUSDT_snap5.parquet | 7f659a8bba62e99e1355069495a5fa33af98409f19072225f13e7e1556aa260e |
| 01b stored c1.json at the tag | 605ea41d87ecacb14bae0aff811f45dc65e8f2808def808bf26b81b8d1a73368 |
| results/build/cryptostruct_BTCUSDT_2026-09-01/book_check.json | d80552e4dfe50a4d1e19b1e540806d1cfc78e7caecb8c60358f7be88f3f1bacd |
| results/build/cryptostruct_BTCUSDT_2026-09-01/c1.json | 29a9ed573351d5dafdbd90245273334a41961cf767e6c12e65bd14b401ada15e |
| results/build/cryptostruct_BTCUSDT_2026-09-01/buckets.json | 0a070027670cd3b55c113186ccf9ffbf61467e25ab992f0999fa28341cfa8bf4 |
| results/build/cryptostruct_BTCUSDT_2026-09-01/markout.json | 72a1f0e3fdd8efa21371c90f24064442b90097f689accddbde8276d0a6b83b75 |
| results/build/identity_2026-09-01.json | e8f5c774f908119b55d00aa45c8e22f781f31db1703b19803aa4c0523fb3f1c1 |
| results/build/cutoffs_dev_2026-09-01.json | e20894d48f9c1ab077df31239f85eff395d9aed5e9a2958a74e2bfcdb8f50a1a |

The code files' SHA256 at the time of the run are in `CODE_SHA256.txt`. The c1.json here differs in bytes from 01.b's because it also holds the start of data count, the unfilled block and the frozen code checks; the numbers under C1 are the same.

## Tardis vendor days, 2026-12-06
Added the two Tardis first of month days to `days.py` and the runner (audit, book check and C1 only), with two new tests, so 40 pass. Then ran the Tardis copy of 2026-09-01 through the new runner, each unit once.

    python -m s2fc.run tardis BTCUSDT 2026-09-01 next                  # book_check
    python -m s2fc.run tardis BTCUSDT 2026-09-01 next                  # c1

The book check found 36,920,623 top of book rows and 2,028,349 five level rows, none crossed or locked. C1 against 01.b's stored Tardis build result (`v0.1-signal-cost-confirm:01b-signal-cost-confirm/results/build/tardis_BTCUSDT_2026-09-01/c1.json`), compared the same way as above, has all 122 numbers under C1 equal, threshold and feed gaps equal, nothing dropped by the start of data rule. Slope 0.1040 bps per log ms on 16,738 decisions. Written to `results/build/identity_tardis_2026-09-01.json`.
