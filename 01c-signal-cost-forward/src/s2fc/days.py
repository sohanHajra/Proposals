"""Every day 01.c may use, by the rule in PREREGISTRATION.md (Test days). Nothing else is loaded.

The test days are the first 8 Wednesdays whose 00:00 UTC start is at least 24 hours after the lock
time, skipping Wednesdays from 2026-12-21 to 2027-01-03. The reserves are the next two by the same
rule. LOCK_UTC is the latest of the commit, the Zenodo record and the OSF registration. It is written
in by a commit once all three exist, and a test checks that the lists below follow from it.
Until it is written in, every forward day is refused.

A second vendor check runs on Tardis's free first of month files: the first 2 first of month days
whose 00:00 UTC start is at least 24 hours after the lock, outside the same skip window. They
never enter the verdict.
"""
from datetime import datetime, timedelta, timezone

BUILD_DAY = "2026-09-01"

LOCK_UTC = None            # e.g. "2026-12-07T23:10:00Z", filled in once the lock exists

N_TEST = 8
N_RESERVE = 2
SKIP_FROM, SKIP_TO = "2026-12-21", "2027-01-03"      # inclusive, year end holiday weeks


def parse_utc(s):
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def forward_days(lock_utc):
    """(test days, reserves) for a lock time given as 'YYYY-MM-DDTHH:MM:SSZ'."""
    lock = parse_utc(lock_utc)
    d = (lock + timedelta(hours=24)).replace(hour=0, minute=0, second=0, microsecond=0)
    if d < lock + timedelta(hours=24):
        d += timedelta(days=1)
    while d.weekday() != 2:               # Wednesday
        d += timedelta(days=1)
    out = []
    while len(out) < N_TEST + N_RESERVE:
        s = d.strftime("%Y-%m-%d")
        if not (SKIP_FROM <= s <= SKIP_TO):
            out.append(s)
        d += timedelta(days=7)
    return tuple(out[:N_TEST]), tuple(out[N_TEST:])


N_VENDOR = 2


def vendor_days(lock_utc):
    """The Tardis first of month days for a lock time given as 'YYYY-MM-DDTHH:MM:SSZ'."""
    lock = parse_utc(lock_utc)
    y, m = lock.year, lock.month
    out = []
    while len(out) < N_VENDOR:
        d = datetime(y, m, 1, tzinfo=timezone.utc)
        s = d.strftime("%Y-%m-%d")
        if d >= lock + timedelta(hours=24) and not (SKIP_FROM <= s <= SKIP_TO):
            out.append(s)
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return tuple(out)


# The lists for a lock no later than 2026-12-08 00:00 UTC. The lock commit replaces them with
# forward_days(LOCK_UTC) if the lock lands later.
TEST_DAYS = ("2026-12-09", "2026-12-16", "2027-01-06", "2027-01-13",
             "2027-01-20", "2027-01-27", "2027-02-03", "2027-02-10")
RESERVE_DAYS = ("2027-02-17", "2027-02-24")
VENDOR_DAYS = ("2027-02-01", "2027-03-01")     # 2027-01-01 falls in the skip window

# (source, symbol) -> (role, days)
PLAN = {("cryptostruct", "BTCUSDT"): {"test": TEST_DAYS, "reserve": RESERVE_DAYS},
        ("tardis", "BTCUSDT"): {"vendor": VENDOR_DAYS}}

# what may be loaded on the build day (2026-09-01 only). Tardis is there only for the bucket cutoffs,
# which were computed once and are read from their stored file.
BUILD = {("cryptostruct", "BTCUSDT"), ("tardis", "BTCUSDT")}


def role(source, sym, day):
    """The role of a listed day, or None if the day is not listed for that source and symbol."""
    for r, days in PLAN.get((source, sym), {}).items():
        if day in days:
            return r
    return None


def day_has_passed(day, now=None):
    """True once the whole UTC day is over."""
    now = now or datetime.now(timezone.utc)
    end = datetime.strptime(day, "%Y-%m-%d").replace(tzinfo=timezone.utc) + timedelta(days=1)
    return now >= end
