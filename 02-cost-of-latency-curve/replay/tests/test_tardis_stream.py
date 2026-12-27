import gzip
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import tardis  # noqa: E402

DAY = "2026-10-01"
MAN = """# Data manifest

| File | Source | Role | Landed | Size (bytes) | SHA256 |
|---|---|---|---|---|---|

Notes below the table.
"""


def write(raw, kind, sym, body):
    p = raw / tardis.file_name(kind, DAY, sym)
    with gzip.open(p, "wt") as f:
        f.write(body)
    return p


L2 = ("exchange,symbol,timestamp,local_timestamp,is_snapshot,side,price,amount\n"
      "binance-futures,{s},1,2,true,bid,10.0,1\nbinance-futures,{s},1,2,true,ask,10.1,1\n"
      "binance-futures,{s},3,4,false,bid,10.0,0\n")
TR = ("exchange,symbol,timestamp,local_timestamp,id,side,price,amount\n"
      "binance-futures,{s},1000,1002,7,buy,10.1,1\nbinance-futures,{s},1000,1003,8,buy,10.2,1\n"
      "binance-futures,{s},2000,2001,9,sell,10.0,1\n")


@pytest.fixture
def lab(tmp_path):
    raw = tmp_path / "raw"
    raw.mkdir()
    for s in ("AAAUSDT", "BBBUSDT"):
        write(raw, "incremental_book_L2", s, L2.format(s=s))
        write(raw, "trades", s, TR.format(s=s))
    write(raw, "trades", "CCCUSDT", TR.format(s="CCCUSDT"))
    man = tmp_path / "MANIFEST.md"
    man.write_text(MAN)
    return raw, man


def test_register_adds_rows_inside_the_table_once(lab):
    raw, man = lab
    added, missing = tardis.register(DAY, ["AAAUSDT", "bbbusdt", "CCCUSDT"], raw, man, "Build day", landed="2026-12-27")
    assert len(added) == 5 and missing == [tardis.file_name("incremental_book_L2", DAY, "CCCUSDT")]
    text = man.read_text()
    assert text.rstrip().endswith("Notes below the table.")
    rows = tardis.manifest_rows(text)
    f = raw / tardis.file_name("trades", DAY, "AAAUSDT")
    assert rows[f.name] == (f.stat().st_size, tardis.sha256(f))
    again, _ = tardis.register(DAY, ["AAAUSDT"], raw, man, "Build day")
    assert again == []


def test_register_refuses_a_changed_file(lab):
    raw, man = lab
    tardis.register(DAY, ["AAAUSDT"], raw, man, "Build day")
    write(raw, "trades", "AAAUSDT", TR.format(s="AAAUSDT") + "binance-futures,AAAUSDT,3000,3001,10,buy,10.3,1\n")
    with pytest.raises(ValueError):
        tardis.register(DAY, ["AAAUSDT"], raw, man, "Build day")


def test_stream_one_symbol_at_a_time(lab):
    raw, man = lab
    tardis.register(DAY, ["AAAUSDT", "BBBUSDT", "CCCUSDT"], raw, man, "Build day")
    got = list(tardis.stream_day(DAY, ["AAAUSDT", "BBBUSDT", "CCCUSDT"], raw, man, committed=False))
    assert [s for s, _ in got] == ["AAAUSDT", "BBBUSDT", "CCCUSDT"]
    ts, snap, side, px, amt = next(got[0][1]["incremental_book_L2"])
    assert ts.tolist() == [2, 2, 4] and snap.tolist() == [True, True, False] and side.tolist() == [0, 1, 0]
    lt, tp, buy, ex = got[1][1]["trades"]
    assert ex.tolist() == [1000, 1000, 2000] and buy.tolist() == [True, True, False]
    assert got[2][1]["incremental_book_L2"] is None


def test_stream_refuses_a_file_without_a_row(lab):
    raw, man = lab
    tardis.register(DAY, ["AAAUSDT"], raw, man, "Build day")
    with pytest.raises(ValueError):
        list(tardis.stream_day(DAY, ["AAAUSDT", "BBBUSDT"], raw, man, committed=False))


def test_stream_needs_the_row_committed(lab, tmp_path):
    raw, man = lab
    g = ["git", "-C", str(tmp_path), "-c", "user.name=t", "-c", "user.email=t@t"]
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    subprocess.run(g + ["add", "MANIFEST.md"], check=True)
    subprocess.run(g + ["commit", "-q", "-m", "empty manifest"], check=True)
    tardis.register(DAY, ["AAAUSDT"], raw, man, "Build day")
    with pytest.raises(ValueError):
        list(tardis.stream_day(DAY, ["AAAUSDT"], raw, man))
    subprocess.run(g + ["commit", "-q", "-am", "rows"], check=True)
    assert [s for s, _ in tardis.stream_day(DAY, ["AAAUSDT"], raw, man)] == ["AAAUSDT"]


def test_struck_rows_do_not_count():
    text = MAN.replace("|---|---|---|---|---|---|", "|---|---|---|---|---|---|\n| ~~x.csv.gz~~ | a | b | c | 1 | ab |")
    assert tardis.manifest_rows(text) == {}
