import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import engine as E  # noqa: E402
import model_books as MB  # noqa: E402

T0 = 1_000_000_000
TICK = 1.0
L, TR = E.LEVEL, E.TRADE


def ev(rows):
    return MB.events(rows)


def snap(t, bids, asks):
    return ([(t, L, 0, p, q, True) for p, q in bids] + [(t, L, 1, p, q, True) for p, q in asks])


def one(rows, settings, premia=None, delta=2.0, T=1.0, qty=1.0):
    res = E.run_day(ev(rows), 0, TICK, delta, premia or {}, settings, qty=qty, T=T, episodes=[T0])
    return {k: v[0] for k, v in res["values"].items()}, res


def test_cross_walks_the_bids():
    v, _ = one(snap(T0 - 1, [(100, 0.5), (99, 1)], [(102, 1)]), [E.Setting("cross")], qty=1.0)
    assert v["cross"] == pytest.approx(-0.5)


def test_zero_latency_waits_its_turn_in_the_queue():
    rows = snap(T0 - 1, [(100, 5)], [(102, 3)])
    rows += [(T0 + 100, TR, 1, 102, 2.0, False), (T0 + 200, TR, 1, 102, 2.0, False)]
    v, _ = one(rows, [E.Setting("zero", queue=q) for q in E.RULES])
    assert v["zero/front"] == pytest.approx(2.0)
    assert v["zero/back"] == pytest.approx(2.0)


def test_zero_latency_reprices_to_the_back_of_the_new_queue():
    rows = snap(T0 - 1, [(100, 5)], [(102, 0.5)])
    rows += [(T0 + 50, L, 0, 101, 5.0, False), (T0 + 60, L, 1, 103, 4.0, False), (T0 + 100, TR, 1, 103, 3.0, False),
             (T0 + 150, TR, 1, 103, 2.0, False)]
    v, _ = one(rows, [E.Setting("zero")])
    assert v["zero/front"] == pytest.approx(103 - 100)


def test_unsold_at_the_horizon_sells_at_the_bid_then():
    rows = snap(T0 - 1, [(100, 5)], [(102, 1)]) + [(T0 + 1_000_000, L, 0, 97, 5.0, False),
                                                  (T0 + 1_000_000, L, 0, 100, 0.0, False)]
    v, _ = one(rows, [E.Setting("zero")], T=1.0)
    assert v["zero/front"] == pytest.approx(-3.0)


def test_delay_book_moves_through_the_order_before_it_lands():
    rows = snap(T0 - 1, [(100, 5)], [(102, 1)]) + [(T0 + 50_000, L, 0, 103, 1.0, False),
                                                  (T0 + 50_000, L, 1, 105, 1.0, False)]
    prem = {(100, "section3"): np.array([2.0] + [math.inf] * 8)}
    st = [E.Setting("delay", 100, "front", a) for a in E.ARRIVALS]
    v, _ = one(rows, st, prem)
    assert v["100ms/front/walk/section3"] == pytest.approx(3.0)
    assert v["100ms/front/limit/section3"] == pytest.approx(2.0)


def test_walk_stops_at_the_limit_and_the_rest_rests():
    rows = snap(T0 - 1, [(100, 0.4), (98, 5)], [(102, 1)]) + [(T0 + 150_000, TR, 1, 100, 1.0, False)]
    prem = {(100, "section3"): np.array([-1.0] + [math.inf] * 8)}
    v, _ = one(rows, [E.Setting("delay", 100)], prem)
    # 0.4 at 100 when it lands at 99, the other 0.6 rests at 99 and is traded through at 100
    assert v["100ms/front/walk/section3"] == pytest.approx(0.4 * 0 + 0.6 * -1)


def test_no_order_for_an_infinite_premium_and_the_market_order_lands_at_T():
    rows = snap(T0 - 1, [(100, 5)], [(102, 1)]) + [(T0 + 300_000, TR, 1, 200, 1.0, False),
                                                  (T0 + 1_000_000, L, 0, 96, 5.0, False),
                                                  (T0 + 1_000_000, L, 0, 100, 0.0, False)]
    prem = {(100, "section3"): np.array([math.inf] * 9)}
    v, _ = one(rows, [E.Setting("delay", 100)], prem)
    assert v["100ms/front/walk/section3"] == pytest.approx(-4.0)


def test_trades_at_a_landing_time_go_to_the_order_it_replaces():
    rows = snap(T0 - 1, [(100, 5)], [(110, 1)]) + [(T0 + 200_000, TR, 1, 104, 1.0, False)]
    prem = {(100, "section3"): np.array([4.0, 3.0] + [math.inf] * 7)}
    v, _ = one(rows, [E.Setting("delay", 100)], prem)
    assert v["100ms/front/walk/section3"] == pytest.approx(4.0)


def test_bid_through_only_fills_when_switched_on():
    rows = snap(T0 - 1, [(100, 5)], [(110, 1)]) + [(T0 + 150_000, L, 0, 106, 1.0, False),
                                                  (T0 + 1_000_000, L, 0, 101, 5.0, False),
                                                  (T0 + 1_000_000, L, 0, 106, 0.0, False)]
    prem = {(100, "section3"): np.array([5.0] + [math.inf] * 8)}
    v, _ = one(rows, [E.Setting("delay", 100), E.Setting("delay", 100, bid_through=True)], prem)
    assert v["100ms/front/walk/section3"] == pytest.approx(1.0)
    assert v["100ms/front/walk/section3/bid_through"] == pytest.approx(5.0)


def test_queue_rules_split_on_a_cancel():
    rows = snap(T0 - 1, [(100, 5)], [(104, 3)])
    rows += [(T0 + 150_000, L, 1, 104, 5.0, False), (T0 + 160_000, L, 1, 104, 3.0, False),
             (T0 + 170_000, TR, 1, 104, 2.0, False), (T0 + 1_000_000, L, 0, 99, 5.0, False),
             (T0 + 1_000_000, L, 0, 100, 0.0, False)]
    prem = {(100, "section3"): np.array([4.0] + [math.inf] * 8)}
    v, _ = one(rows, [E.Setting("delay", 100, q) for q in ("front", "back")], prem)
    assert v["100ms/front/walk/section3"] == pytest.approx(4.0)
    assert v["100ms/back/walk/section3"] == pytest.approx(-1.0)


def test_skips_a_crossed_book():
    _, res = one(snap(T0 - 1, [(103, 5)], [(102, 1)]), [E.Setting("cross")])
    assert res["skipped"] == 1 and math.isnan(res["values"]["cross"][0])


def test_replay_refuses_when_results_exist(tmp_path):
    out = tmp_path / "r.json"
    out.write_text("{}")
    with pytest.raises(FileExistsError):
        E.replay(out, ev(snap(T0 - 1, [(100, 5)], [(102, 1)])), 0, TICK, 2.0, {}, [E.Setting("cross")], {},
                 episodes=[T0])


def direct(bid, buys, t0, dt, u_ticks, dticks, n):
    """The Section 3 trader worked out by hand on one simulated path, in ticks over the first bid."""
    m = len(u_ticks)
    for i in range(m):
        if u_ticks[i] is None:
            continue
        la = bid[i] + u_ticks[i]
        if bid[i + 1] >= la:
            return bid[i + 1] - bid[0]
        lo, hi = t0 + (i + 1) * dt, t0 + (i + 2) * dt
        if any(lo < t <= hi and p >= la for t, p in buys):
            return la - bid[0]
    return bid[m + 1] - bid[0]


def direct_zero(bid, buys, t0, T_us, dticks, n):
    """The peg sells at the ask to the first buyer, which is the bid then plus delta."""
    first = [p for t, p in sorted(buys) if t0 < t <= t0 + T_us]
    return first[0] - bid[0] if first else bid[n] - bid[0]


@pytest.mark.parametrize("dt_ms", [100, 500])
def test_engine_matches_the_model_path_by_path(dt_ms):
    rng = np.random.default_rng(7)
    sigma, delta, mu, tick, T = 0.05, 0.058, 0.3, 0.058 / 1000, 10.0
    dt = dt_ms * 1000
    n = int(T * 1000 / dt_ms)
    u = np.full(n - 1, 0.7 * delta)
    u[2] = math.inf
    u[5] = -0.3 * delta
    rows, paths, starts = [], [], []
    for e in range(60):
        t0 = T0 + e * 30_000_000
        r, bid = MB.episode(rng, t0, dt, n, sigma, delta, mu, tick, 1_000_000, t0 + T * 1e6)
        rows += r
        paths.append((t0, bid, [(x[0], x[3]) for x in r if x[1] == TR]))
        starts.append(t0)
    st = [E.Setting("cross"), E.Setting("zero"), E.Setting("delay", dt_ms)]
    res = E.run_day(MB.events(rows), 0, tick, delta, {(dt_ms, "section3"): u}, st, T=T, episodes=starts)
    ut = [None if x == math.inf else math.floor(x / tick + 1e-9) for x in u]
    for e, (t0, bid, buys) in enumerate(paths):
        assert res["values"]["cross"][e] == pytest.approx(0.0, abs=1e-12)
        assert res["values"]["zero/front"][e] == pytest.approx(direct_zero(bid, buys, t0, int(T * 1e6), 1000, n) * tick,
                                                               abs=1e-12)
        got = res["values"][f"{dt_ms}ms/front/walk/section3"][e]
        assert got == pytest.approx(direct(bid, buys, t0, dt, ut, 1000, n) * tick, abs=1e-12)


def test_figure6_market_order_lands_one_slot_after_T():
    rows = snap(T0 - 1, [(100, 5)], [(102, 1)]) + [(T0 + 1_000_000, L, 0, 96, 5.0, False),
                                                  (T0 + 1_000_000, L, 0, 100, 0.0, False),
                                                  (T0 + 1_100_000, L, 0, 93, 5.0, False),
                                                  (T0 + 1_100_000, L, 0, 96, 0.0, False)]
    prem = {(100, "section3"): np.array([math.inf] * 9), (100, "figure6"): np.array([math.inf] * 10)}
    st = [E.Setting("delay", 100, counting=c) for c in ("section3", "figure6")]
    v, _ = one(rows, st, prem)
    assert v["100ms/front/walk/section3"] == pytest.approx(-4.0)
    assert v["100ms/front/walk/figure6"] == pytest.approx(-7.0)


def test_random_rule_is_seeded():
    rows = snap(T0 - 1, [(100, 5)], [(104, 3)])
    rows += [(T0 + 150_000, L, 1, 104, 9.0, False), (T0 + 160_000, L, 1, 104, 4.0, False),
             (T0 + 170_000, TR, 1, 104, 2.5, False)]
    prem = {(100, "section3"): np.array([4.0] + [math.inf] * 8)}
    a, _ = one(rows, [E.Setting("delay", 100, "random")], prem)
    b, _ = one(rows, [E.Setting("delay", 100, "random")], prem)
    assert a == b
