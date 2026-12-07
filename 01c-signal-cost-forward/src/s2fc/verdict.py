"""The C1 forward verdict on BTCUSDT from the per day files (PREREGISTRATION.md, C1 forward verdict).

The verdict days are the 8 test days, each one left out replaced by the next reserve in order.
A day is left out by its audit (gap rule or a failed file) or by its book check (crossed book).
With s surviving days, C1 holds forward if all of these are true
  1. the slope interval is above zero on at least NEED[s] days and below zero on none
  2. mean walk dS(500 ms) is at least 0.1 bps on at least NEED[s] days
  3. the mean slope over the surviving days is at least 0.047 bps per log ms
where NEED[8] = 7 and NEED[7] = 7. With 6 or fewer surviving days there is no verdict, the result is
underpowered. More than 8 can't happen, since reserves only replace days that were left out.

  python -m s2fc.verdict        writes results/verdict/verdict_BTCUSDT.json once every day is done
"""
import json
import sys

import numpy as np

from .days import TEST_DAYS, RESERVE_DAYS
from .guard import Refused
from .paths import RESULTS

NEED = {8: 7, 7: 7}
MIN_MEAN_SLOPE = 0.047                  # half the 01.b mean of 0.0935
PI_MEAN_8 = (0.083, 0.105)              # 95% prediction interval for the mean of 8 new days, from 01.b


def day_state(day, role, results=RESULTS, source="cryptostruct", sym="BTCUSDT"):
    f = results / role / f"{source}_{sym}_{day}"
    a = f / "audit.json"
    if a.exists() and json.loads(a.read_text())["gap_rule"]["left_out"]:
        return "left_out", None
    b = f / "book_check.json"
    if b.exists() and json.loads(b.read_text())["stop"]:
        return "left_out", None
    if (f / "c1.json").exists():
        c = json.loads((f / "c1.json").read_text())["C1"]
        return "survived", dict(c["day_counts"], slope=c["walk"]["slope_bps_per_logms"]["est"])
    return "pending", None


def verdict_days(states_test, states_reserve, n=8):
    """The days the verdict reads, from {day: state} for the test days and the reserves in order.
    A reserve is used for each day left out, a reserve that is itself left out included."""
    out = {d: s for d, s in states_test.items() if s[0] != "left_out"}
    left = [d for d, s in states_test.items() if s[0] == "left_out"]
    used = []
    for d, s in states_reserve.items():
        if len(out) >= n:
            break
        used.append(d)
        if s[0] == "left_out":
            left.append(d)
        else:
            out[d] = s
    return out, sorted(left), used


def tally(states, left_out=(), reserves_used=()):
    """states: {day: (state, counts)} for the verdict days."""
    pending = [d for d, s in states.items() if s[0] == "pending"]
    if pending:
        raise Refused(f"days not finished: {pending}")
    surv = {d: s[1] for d, s in states.items() if s[0] == "survived"}
    n = len(surv)
    out = dict(surviving=n, surviving_days=sorted(surv), left_out=sorted(left_out), reserves_used=list(reserves_used))
    if n not in NEED:
        out.update(underpowered=True, holds=None, need=None)
        return out
    need = NEED[n]
    above = sum(s["slope_interval_above_zero"] for s in surv.values())
    below = sum(s["slope_interval_below_zero"] for s in surv.values())
    big = sum(s["mean_dS_500ms_at_least_0_1"] for s in surv.values())
    mean_slope = float(np.mean([s["slope"] for s in surv.values()]))
    c1 = dict(above=above, below=below, dS500_at_least_0_1=big, mean_slope=mean_slope,
              item1=above >= need and below == 0, item2=big >= need, item3=mean_slope >= MIN_MEAN_SLOPE)
    lo, hi = PI_MEAN_8
    c1["mean_slope_vs_01b_range"] = "smaller" if mean_slope < lo else ("larger" if mean_slope > hi else "inside")
    out.update(underpowered=False, need=need, C1=c1, holds=bool(c1["item1"] and c1["item2"] and c1["item3"]))
    return out


def main():
    st = {d: day_state(d, "test") for d in TEST_DAYS}
    sr = {d: day_state(d, "reserve") for d in RESERVE_DAYS}
    days, left, used = verdict_days(st, sr)
    out = tally(days, left, used)
    f = RESULTS / "verdict" / "verdict_BTCUSDT.json"
    if f.exists():
        raise Refused(f"{f} exists")
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    try:
        main()
    except Refused as e:
        print("Refusing:", e, file=sys.stderr); sys.exit(1)
