"""The 01.c runner. One listed day, one unit at a time, each unit once. Built from 01.b's runner.

Usage
  python -m s2fc.run SOURCE SYM DAY next     run the next unit of that day
  python -m s2fc.run SOURCE SYM DAY status   list the units and which are done
  python -m s2fc.run SOURCE SYM DAY leave_out "REASON"   a day whose file failed (copy, MD5 or read)

SOURCE is cryptostruct, or tardis for the two first of month vendor days, and SYM is BTCUSDT. Only the days in s2fc.days are accepted, plus
2026-09-01 for building, which reads 01.b's converted files (S2FC_DATA, build day only). Every unit
writes its own file under results/ROLE/SOURCE_SYM_DAY/ and refuses to start if that file is already
there, so nothing is rerun.

  convert_tt     CryptoStruct top of book and trades to parquet (forward days)
  convert_depth  CryptoStruct five levels from the depth stream (forward days)
  audit          checks and the gap rule decision. A day the rule leaves out stops here
  book_check     the crossed book guard. A crossed or locked row stops the day, loudly
  c1             C1 as in 01.b, after the start of data rule, with the five level width penalty,
                 the full fills subset and the share five levels can't fill next to it
  buckets        signal strength buckets (secondary)
  markout        net value of the signal (secondary)

A forward day is refused unless the lock time is written in s2fc.days, the UTC day is over, a
reserve is only used in place of a test day that was left out, the 01 code is the same code as tag
v0.1-signal-to-fill (docstrings and comments aside), the copy in src/s2fc differs from 01.b's tag
in only the listed files, and its file has an MD5 row in data/MANIFEST.md.
"""
import hashlib
import json
import os
import re
import resource
import sys
import time

from .paths import RESULTS, ROOT, S2F_TAG
from .days import (BUILD_DAY, TEST_DAYS, RESERVE_DAYS, VENDOR_DAYS, LOCK_UTC, forward_days, vendor_days,
                   day_has_passed)
from .guard import check_day_allowed, Refused, runner

QTY_BTC = 0.01
TICK = {"BTCUSDT": 0.1}
MANIFEST = ROOT / "data" / "MANIFEST.md"


class Stopped(Refused):
    pass


def units(source, sym, day):
    if day == BUILD_DAY:
        return ["book_check", "c1", "buckets", "markout"]       # 01.b's converted files and audit
    if source == "tardis":
        return ["audit", "book_check", "c1"]                    # vendor check, C1 only
    return ["convert_tt", "convert_depth", "audit", "book_check", "c1", "buckets", "markout"]


def folder(source, sym, day, role):
    return RESULTS / role / f"{source}_{sym}_{day}"


def unit_file(source, sym, day, role, unit):
    return folder(source, sym, day, role) / f"{unit}.json"


def left_out_reason(source, sym, day, role):
    """Why a day is left out, or None. The gap rule or a failed file (audit), or a crossed book."""
    a = unit_file(source, sym, day, role, "audit")
    if a.exists():
        g = json.loads(a.read_text())["gap_rule"]
        if g["left_out"]:
            return g.get("reason", "gap rule")
    b = unit_file(source, sym, day, role, "book_check")
    if b.exists() and json.loads(b.read_text())["stop"]:
        return "crossed or locked book"
    return None


def reserve_allowed(day):
    """The i-th reserve may run only if at least i of the test days and earlier reserves were left out."""
    i = RESERVE_DAYS.index(day)
    n_out = sum(left_out_reason("cryptostruct", "BTCUSDT", d, "test") is not None for d in TEST_DAYS)
    n_out += sum(left_out_reason("cryptostruct", "BTCUSDT", d, "reserve") is not None for d in RESERVE_DAYS[:i])
    return n_out >= i + 1


def frozen_ok():
    from .frozen import s2f_check, copy_check
    a = s2f_check()
    if not a["ok"]:
        raise Refused(f"the 01 code differs from {S2F_TAG} as code: {a}")
    b = copy_check()
    if not b["ok"]:
        raise Refused(f"src/s2fc differs from 01.b's tag in files not listed: {b}")
    return dict(s2f=a, copy=b)


def forward_ok(day, role):
    if LOCK_UTC is None:
        raise Refused("the lock time is not written in s2fc.days yet")
    if forward_days(LOCK_UTC) != (TEST_DAYS, RESERVE_DAYS):
        raise Refused("the day lists in s2fc.days don't follow from LOCK_UTC")
    if vendor_days(LOCK_UTC) != VENDOR_DAYS:
        raise Refused("the vendor days in s2fc.days don't follow from LOCK_UTC")
    if not day_has_passed(day):
        raise Refused(f"{day} has not finished in UTC")
    if role == "reserve" and not reserve_allowed(day):
        raise Refused(f"reserve {day} is not needed. Not enough test days were left out")


def manifest_md5(name):
    """The MD5 written for a bought file in data/MANIFEST.md before it was copied in."""
    for line in MANIFEST.read_text().splitlines():
        m = re.match(r"\|\s*(\S+)\s*\|\s*([0-9a-f]{32})\s*\|", line)
        if m and m.group(1) == name:
            return m.group(2)
    return None


def md5_ok(source, sym, day):
    """Forward files must have an MD5 row and match it. Raises Refused otherwise."""
    if day == BUILD_DAY:
        return True
    if source == "tardis":
        from .paths import RAW
        files = [RAW / "tardis" / f"binance-futures_{k}_{day}_{sym}.csv.gz"
                 for k in ("book_ticker", "trades", "book_snapshot_5")]
    else:
        from .cryptostruct import raw_file
        files = [raw_file(day, sym)]
    for f in files:
        _md5_one(f)
    return True


def _md5_one(f):
    want = manifest_md5(f.name)
    if want is None:
        raise Refused(f"{f.name} has no MD5 row in data/MANIFEST.md")
    if not f.exists():
        raise Refused(f"{f.name} is not copied in. If it can't be, use leave_out")
    h = hashlib.md5()
    with open(f, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 24), b""):
            h.update(chunk)
    if h.hexdigest() != want:
        raise Refused(f"{f.name} MD5 {h.hexdigest()} differs from MANIFEST {want}. Use leave_out")


def leave_out(source, sym, day, reason):
    """Write the day's audit as left out because its file failed, before any unit has run."""
    role, us, done = state(source, sym, day)
    if day == BUILD_DAY:
        raise Refused("the build day is not left out")
    a = unit_file(source, sym, day, role, "audit")
    if a.exists():
        raise Refused(f"{a} exists already")
    if done:
        raise Refused(f"units already ran for {day}: {done}")
    res = dict(unit="audit", source=source, symbol=sym, day=day, role=role,
               gap_rule=dict(left_out=True, reason=f"file failed: {reason}"))
    a.parent.mkdir(parents=True, exist_ok=True)
    a.write_text(json.dumps(res, indent=1))
    print("wrote", a, flush=True)
    return res


def state(source, sym, day):
    role = check_day_allowed(day, sym, source)
    us = units(source, sym, day)
    done = [u for u in us if unit_file(source, sym, day, role, u).exists()]
    return role, us, done


def run_next(source, sym, day):
    role, us, done = state(source, sym, day)
    checks = frozen_ok()
    if day != BUILD_DAY:
        forward_ok(day, role)
        if os.environ.get("S2FC_DATA") or os.environ.get("S2FC_RESULTS"):
            raise Refused("S2FC_DATA or S2FC_RESULTS is set. Forward days run only on the project folders")
    why = left_out_reason(source, sym, day, role)
    if why:
        raise Refused(f"{day} was left out ({why})")
    todo = [u for u in us if u not in done]
    if not todo:
        raise Refused(f"every unit of {source} {sym} {day} has run")
    if done != us[:len(done)]:
        raise Refused(f"units done out of order: {done}")
    unit = todo[0]
    out = unit_file(source, sym, day, role, unit)
    if not done:
        md5_ok(source, sym, day)
    t0 = time.time()
    with runner():
        res = do_unit(source, sym, day, unit)
    res = {**res, **dict(unit=unit, source=source, symbol=sym, day=day, role=role, seconds=round(time.time() - t0, 1),
                        peak_memory_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024),
                        frozen_code_checks=dict(s2f_ok=checks["s2f"]["ok"],
                                                s2f_text_differs_code_same=checks["s2f"]["text_differs_code_same"],
                                                copy_ok=checks["copy"]["ok"]))}
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        raise Refused(f"{out} appeared during the run, not overwriting it")
    out.write_text(json.dumps(res, indent=1, default=float))
    print("wrote", out, flush=True)
    if unit == "book_check" and res["stop"]:
        raise Stopped(f"CROSSED OR LOCKED BOOK on {day}. Stopped. Rows are in {out}. "
                      "Write it in the integrity log. The day counts as left out and a reserve takes its place")
    return res


def decisions(book, S):
    """C1's signal decisions at the frozen threshold, then the start of data rule."""
    from . import analysis
    from .rules import data_start_keep
    from s2f.signals import frozen_threshold
    thr = frozen_threshold()
    t, side, ngaps = analysis.signal_decisions(book, thr)
    keep = data_start_keep(book, S, t)
    return thr, t[keep], side[keep], ngaps, int((~keep).sum())


def do_unit(source, sym, day, unit):
    from . import load, analysis, audit
    if unit == "convert_tt":
        from . import cryptostruct as cs
        return dict(meta={k: v for k, v in cs.convert_tt(day, sym).items() if k != "header"})
    if unit == "convert_depth":
        from . import cryptostruct as cs
        return dict(meta=cs.convert_depth(day, sym))
    if unit == "audit":
        return audit.audit(source, day, sym, TICK[sym])
    book, tr, S = load.prep(source, day, sym)
    if unit == "book_check":
        from .rules import crossed_rows
        return crossed_rows(book, S, TICK[sym])
    if unit == "c1":
        from .unfilled import registered
        from s2f.taker_followups import taker_arrays
        thr, t, side, ngaps, ndrop = decisions(book, S)
        res = dict(threshold_abs_imbalance=thr, feed_gaps_over_1s=int(ngaps), dropped_start_of_data=ndrop,
                   C1=analysis.c1(book, S, t, side, QTY_BTC))
        walk_S = taker_arrays(book, S, t, side, True, QTY_BTC)["S_walk"]
        res["unfilled"] = registered(book, S, t, side, QTY_BTC, walk_S)
        return res
    if unit == "buckets":
        from . import buckets
        return dict(buckets=buckets.run(book, S, QTY_BTC))
    if unit == "markout":
        from . import markout
        thr, t, side, ngaps, ndrop = decisions(book, S)
        return dict(markout=markout.run(book, S, t, side, QTY_BTC))
    raise ValueError(unit)


def main(argv):
    if not ((len(argv) == 4 and argv[3] in ("next", "status")) or (len(argv) == 5 and argv[3] == "leave_out")):
        print(__doc__); return 2
    source, sym, day, what = argv[:4]
    try:
        if what == "leave_out":
            leave_out(source, sym, day, argv[4])
        elif what == "status":
            role, us, done = state(source, sym, day)
            print(json.dumps(dict(role=role, units=us, done=done)))
        else:
            run_next(source, sym, day)
    except Stopped as e:
        print("STOPPED:", e, file=sys.stderr)
        return 3
    except Refused as e:
        print("Refusing:", e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
