import pytest

from s2fc.verdict import tally, verdict_days
from s2fc.guard import Refused


def day(above=True, below=False, big=True, slope=0.09):
    return ("survived", dict(slope_interval_above_zero=above, slope_interval_below_zero=below,
                             mean_dS_500ms_at_least_0_1=big, slope=slope))


def days(n, **misses):
    return {f"d{i}": day() for i in range(n)}


def test_eight_all_pass():
    r = tally(days(8))
    assert r["holds"] and r["need"] == 7 and r["C1"]["mean_slope_vs_01b_range"] == "inside"


def test_eight_one_miss_passes_two_fail():
    s = days(8); s["d0"] = day(above=False)
    assert tally(s)["holds"]
    s["d1"] = day(above=False)
    assert tally(s)["holds"] is False
    s = days(8); s["d0"] = day(big=False); s["d1"] = day(big=False)
    assert tally(s)["holds"] is False


def test_any_day_below_zero_fails():
    s = days(8); s["d0"] = day(above=False, below=True)
    assert tally(s)["holds"] is False


def test_seven_need_all_seven():
    s = days(7)
    assert tally(s)["holds"] and tally(s)["need"] == 7
    s["d0"] = day(above=False)
    assert tally(s)["holds"] is False
    s = days(7); s["d0"] = day(big=False)
    assert tally(s)["holds"] is False


@pytest.mark.parametrize("n", [0, 3, 6])
def test_six_or_fewer_underpowered(n):
    r = tally(days(n))
    assert r["underpowered"] and r["holds"] is None


def test_mean_slope_floor():
    s = {f"d{i}": day(slope=0.046) for i in range(8)}
    r = tally(s)
    assert r["C1"]["item1"] and r["C1"]["item2"] and not r["C1"]["item3"] and r["holds"] is False
    assert r["C1"]["mean_slope_vs_01b_range"] == "smaller"


def test_pending_refuses():
    s = days(7); s["d7"] = ("pending", None)
    with pytest.raises(Refused):
        tally(s)


def test_reserves_replace_left_out_days_in_order():
    t = {f"t{i}": day() for i in range(8)}
    t["t2"] = ("left_out", None)
    r = {"r0": day(), "r1": day()}
    used, left, res = verdict_days(t, r)
    assert len(used) == 8 and "r0" in used and "r1" not in used and left == ["t2"] and res == ["r0"]
    r = {"r0": ("left_out", None), "r1": day()}
    used, left, res = verdict_days(t, r)
    assert len(used) == 8 and "r1" in used and left == ["r0", "t2"] and res == ["r0", "r1"]
    t["t3"] = ("left_out", None); t["t4"] = ("left_out", None)
    used, left, res = verdict_days(t, {"r0": day(), "r1": day()})
    assert len(used) == 7 and tally(used)["need"] == 7
