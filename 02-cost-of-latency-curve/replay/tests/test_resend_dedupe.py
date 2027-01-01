"""The two rules decided on 2026-12-31 after the 1 ms checks, on hand built books, in both engines.

A. A delayed trader's landing at the price of its resting order keeps its place (resend="keep", the
default), or goes to the back as before (resend="reset").
B. A drop at the order's price followed within dedupe_ms by a buy trade of the same size there counts once.
"""

import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import engine as E  # noqa: E402
import fast_engine as F  # noqa: E402
import model_books as MB  # noqa: E402

T0 = 1_000_000_000
L, TR = E.LEVEL, E.TRADE
MS = 1000


def snap(t, bids, asks):
    return [(t, L, 0, p, q, True) for p, q in bids] + [(t, L, 1, p, q, True) for p, q in asks]


def run(engine, rows, settings, premia=None, delta=4.0, T=1.0):
    ev = MB.events(rows)
    kw = dict(qty=1.0, T=T, episodes=[T0])
    if engine == "fast":
        res = F.run_day(ev, 0, 1.0, delta, premia or {}, settings, lo=0, size=1000, **kw)
    else:
        res = E.run_day(ev, 0, 1.0, delta, premia or {}, settings, **kw)
    return {k: v[0] for k, v in res["values"].items()}


PREM = {(100, "section3"): np.array([4.0, 4.0] + [math.inf] * 7)}


def resend_book():
    # 5 ahead at 104 when the first order lands at 100 ms, 5 more join behind at 150 ms, the second
    # landing at 200 ms is at the same price, then a buy of 6 at 104 at 250 ms
    rows = snap(T0 - 1, [(100, 5)], [(104, 5)])
    rows += [(T0 + 150 * MS, L, 1, 104, 10.0, False), (T0 + 250 * MS, TR, 1, 104, 6.0, False)]
    return rows


@pytest.mark.parametrize("engine", ["plain", "fast"])
def test_same_price_landing_keeps_its_place(engine):
    v = run(engine, resend_book(), [E.Setting("delay", 100)], PREM)
    assert v["100ms/front/walk/section3"] == pytest.approx(4.0)


@pytest.mark.parametrize("engine", ["plain", "fast"])
def test_reset_goes_to_the_back_as_before(engine):
    v = run(engine, resend_book(), [E.Setting("delay", 100, resend="reset")], PREM)
    assert v["100ms/front/walk/section3/reset"] == pytest.approx(0.0)


@pytest.mark.parametrize("engine", ["plain", "fast"])
def test_marketable_same_price_landing_works_as_before(engine):
    # the bid reaches 104 at 150 ms, so the second landing at 104 sells 0.5 there and rests the rest,
    # which sells at 100 at the horizon once the bid falls back at 300 ms
    rows = snap(T0 - 1, [(100, 5)], [(104, 5)])
    rows += [(T0 + 150 * MS, L, 1, 104, 0.0, False), (T0 + 150 * MS, L, 1, 106, 5.0, False),
             (T0 + 150 * MS, L, 0, 104, 0.5, False), (T0 + 300 * MS, L, 0, 104, 0.0, False)]
    st = [E.Setting("delay", 100), E.Setting("delay", 100, resend="reset")]
    v = run(engine, rows, st, PREM)
    assert v["100ms/front/walk/section3"] == pytest.approx(2.0)
    assert v["100ms/front/walk/section3/reset"] == pytest.approx(2.0)


def dedupe_book(gap_us, trade_size=2.0):
    # 2 ahead at 104, the ask there drops by 2 at 100 ms, then a buy of trade_size at 104 gap_us later
    rows = snap(T0 - 1, [(100, 5)], [(104, 2)])
    rows += [(T0 + 100 * MS, L, 1, 104, 0.0, False), (T0 + 100 * MS + gap_us, TR, 1, 104, trade_size, False)]
    return rows


@pytest.mark.parametrize("engine", ["plain", "fast"])
def test_drop_then_matching_trade_counts_once(engine):
    st = [E.Setting("zero", dedupe_ms=w) for w in (None, 1, 10)]
    v = run(engine, dedupe_book(1 * MS), st)
    assert v["zero/front"] == pytest.approx(4.0)
    assert v["zero/front/dd1"] == pytest.approx(0.0)
    assert v["zero/front/dd10"] == pytest.approx(0.0)


@pytest.mark.parametrize("engine", ["plain", "fast"])
def test_window_and_size_must_match(engine):
    st = [E.Setting("zero", dedupe_ms=w) for w in (1, 10)]
    v = run(engine, dedupe_book(5 * MS), st)
    assert v["zero/front/dd1"] == pytest.approx(4.0)
    assert v["zero/front/dd10"] == pytest.approx(0.0)
    v = run(engine, dedupe_book(1 * MS, trade_size=3.0), st)
    assert v["zero/front/dd1"] == pytest.approx(4.0)
    assert v["zero/front/dd10"] == pytest.approx(4.0)


@pytest.mark.parametrize("engine", ["plain", "fast"])
def test_drop_then_matching_trade_for_the_delayed_trader(engine):
    rows = snap(T0 - 1, [(100, 5)], [(104, 2)])
    rows += [(T0 + 150 * MS, L, 1, 104, 0.0, False), (T0 + 151 * MS, TR, 1, 104, 2.0, False)]
    prem = {(100, "section3"): np.array([4.0] + [math.inf] * 8)}
    st = [E.Setting("delay", 100, dedupe_ms=w) for w in (None, 1, 10)]
    v = run(engine, rows, st, prem)
    assert v["100ms/front/walk/section3"] == pytest.approx(4.0)
    assert v["100ms/front/walk/section3/dd1"] == pytest.approx(0.0)
    assert v["100ms/front/walk/section3/dd10"] == pytest.approx(0.0)
