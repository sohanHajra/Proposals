import datetime as dt

import pytest

from s2fc import days, run
from s2fc.guard import check_day_allowed, Refused


def test_lists_follow_from_the_rule_for_the_planned_lock():
    assert days.forward_days("2026-12-08T00:00:00Z") == (days.TEST_DAYS, days.RESERVE_DAYS)
    assert days.forward_days("2026-12-07T23:59:59Z") == (days.TEST_DAYS, days.RESERVE_DAYS)


def test_an_hour_late_shifts_by_one():
    t, r = days.forward_days("2026-12-08T01:00:00Z")
    assert t[0] == "2026-12-16" and t[-1] == "2027-02-17" and r == ("2027-02-24", "2027-03-03")


def test_days_are_wednesdays_and_skip_year_end():
    for d in days.TEST_DAYS + days.RESERVE_DAYS:
        assert dt.date.fromisoformat(d).weekday() == 2
    assert "2026-12-23" not in days.TEST_DAYS and "2026-12-30" not in days.TEST_DAYS
    assert len(days.TEST_DAYS) == 8 and len(days.RESERVE_DAYS) == 2


def test_lock_written_in_matches_lists():
    if days.LOCK_UTC is not None:
        assert days.forward_days(days.LOCK_UTC) == (days.TEST_DAYS, days.RESERVE_DAYS)


def test_only_listed_days():
    assert check_day_allowed("2026-09-01", "BTCUSDT", "cryptostruct") == "build"
    assert check_day_allowed("2026-12-09", "BTCUSDT", "cryptostruct") == "test"
    assert check_day_allowed("2027-02-17", "BTCUSDT", "cryptostruct") == "reserve"
    assert check_day_allowed("2027-02-01", "BTCUSDT", "tardis") == "vendor"
    for bad in [("2026-12-23", "BTCUSDT", "cryptostruct"), ("2026-11-18", "BTCUSDT", "cryptostruct"),
                ("2026-12-09", "ETHUSDT", "cryptostruct"), ("2026-12-09", "BTCUSDT", "tardis"),
                ("2027-01-01", "BTCUSDT", "tardis"), ("2027-02-01", "BTCUSDT", "cryptostruct")]:
        with pytest.raises(Refused):
            check_day_allowed(*bad)


def test_day_has_passed():
    now = dt.datetime(2026, 12, 9, 23, 59, tzinfo=dt.timezone.utc)
    assert not days.day_has_passed("2026-12-09", now)
    assert days.day_has_passed("2026-12-09", now + dt.timedelta(minutes=1))


def test_forward_day_refused_without_lock(monkeypatch):
    monkeypatch.setattr(run, "LOCK_UTC", None)
    with pytest.raises(Refused, match="lock time"):
        run.forward_ok("2026-12-09", "test")


def test_forward_day_refused_before_it_ends(monkeypatch):
    monkeypatch.setattr(run, "LOCK_UTC", "2026-12-07T23:00:00Z")
    monkeypatch.setattr(run, "day_has_passed", lambda d: False)
    with pytest.raises(Refused, match="has not finished"):
        run.forward_ok("2026-12-09", "test")


def test_reserve_only_after_a_test_day_is_left_out(monkeypatch, tmp_path):
    monkeypatch.setattr(run, "RESULTS", tmp_path)
    assert not run.reserve_allowed("2027-02-17")
    f = run.unit_file("cryptostruct", "BTCUSDT", "2026-12-16", "test", "audit")
    f.parent.mkdir(parents=True)
    f.write_text('{"gap_rule": {"left_out": true, "reason": "gap rule"}}')
    assert run.reserve_allowed("2027-02-17") and not run.reserve_allowed("2027-02-24")
    g = run.unit_file("cryptostruct", "BTCUSDT", "2027-02-17", "reserve", "book_check")
    g.parent.mkdir(parents=True)
    g.write_text('{"stop": true}')
    assert run.reserve_allowed("2027-02-24")


def test_missing_manifest_row_refuses(monkeypatch, tmp_path):
    m = tmp_path / "MANIFEST.md"
    m.write_text("| file | md5 |\n")
    monkeypatch.setattr(run, "MANIFEST", m)
    with pytest.raises(Refused, match="no MD5 row"):
        run.md5_ok("cryptostruct", "BTCUSDT", "2026-12-09")


def test_units():
    assert run.units("cryptostruct", "BTCUSDT", "2026-12-09") == [
        "convert_tt", "convert_depth", "audit", "book_check", "c1", "buckets", "markout"]
    assert run.units("cryptostruct", "BTCUSDT", "2026-09-01") == ["book_check", "c1", "buckets", "markout"]


def test_vendor_days_follow_from_the_lock():
    assert days.vendor_days("2026-12-08T00:00:00Z") == days.VENDOR_DAYS == ("2027-02-01", "2027-03-01")
    assert days.vendor_days("2026-12-27T00:00:00Z") == ("2027-02-01", "2027-03-01")
    assert days.vendor_days("2027-01-31T00:00:00Z") == ("2027-02-01", "2027-03-01")
    assert days.vendor_days("2027-01-31T00:00:01Z") == ("2027-03-01", "2027-04-01")


def test_vendor_units_and_manifest(monkeypatch, tmp_path):
    assert run.units("tardis", "BTCUSDT", "2027-02-01") == ["audit", "book_check", "c1"]
    m = tmp_path / "MANIFEST.md"
    m.write_text("| file | md5 |\n")
    monkeypatch.setattr(run, "MANIFEST", m)
    with pytest.raises(Refused, match="no MD5 row"):
        run.md5_ok("tardis", "BTCUSDT", "2027-02-01")
