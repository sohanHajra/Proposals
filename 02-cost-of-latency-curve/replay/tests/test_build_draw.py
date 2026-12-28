import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import build_draw  # noqa: E402
import tardis  # noqa: E402

RAW = HERE.parents[2] / "data" / "raw" / "tardis"
V3 = HERE.parent / "results" / "build_inputs_v3" / "2026-10-01_MEUSDT.json"
DAY0 = 1790812800 * 1_000_000


@pytest.mark.skipif(not (RAW / tardis.file_name("trades", "2026-10-01", "MEUSDT")).exists(), reason="no raw file")
def test_streamed_matches_v3_on_meusdt():
    old = json.loads(V3.read_text())
    s, files = next(tardis.stream_day("2026-10-01", ["MEUSDT"], RAW, build_draw.MANIFEST))
    new = build_draw.one("2026-10-01", DAY0, s, files, old["tick"])
    for k in ("sigma_per_sqrt_s", "delta", "mu_buy_per_s", "mu_buy_rows_per_s"):
        assert new[k] == pytest.approx(old[k], rel=1e-12)
    for d, row in old["by_delay"].items():
        assert new["by_delay"][d]["mid_changes"] == row["mid_changes"]
        assert new["by_delay"][d]["r"] == pytest.approx(row["r"], rel=1e-12)
    assert new["l2_prices_off_grid"] == 0
    assert new["lam_per_s"] == pytest.approx(sum(c for _, c in new["jump_law_half_ticks"]) / 86400)


def test_refuses_existing_day(tmp_path, monkeypatch):
    (tmp_path / "2026-10-01_X.json").write_text("{}")
    monkeypatch.setattr(sys, "argv", ["build_draw.py", "2026-10-01", "--raw", str(tmp_path), "--info", "x",
                                      "--out", str(tmp_path)])
    with pytest.raises(SystemExit):
        build_draw.main()
