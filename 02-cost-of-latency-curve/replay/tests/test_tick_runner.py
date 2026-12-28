import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
pytest.importorskip("scipy")
import tick_draw  # noqa: E402
import tick_inputs as ti  # noqa: E402
from msdp import tick  # noqa: E402

OLD = HERE.parent / "results" / "tick" / "2026-10-01_MEUSDT.json"
V4 = HERE.parent / "results" / "build_inputs_v4"


def leaves(d, pre=""):
    if isinstance(d, dict):
        return {k: v for kk, vv in d.items() for k, v in leaves(vv, f"{pre}/{kk}").items()}
    return {pre: d}


def test_default_is_path():
    assert ti.SLOTS["path"] == ("path",) and ti.SLOTS["both"] == ("path", "net")
    src = Path(ti.__file__).read_text()
    assert 'choices=tuple(SLOTS), default="path"' in src


def test_net_reproduces_the_first_run():
    old = json.loads(OLD.read_text())
    law = {k: c for k, c in old["jump_law_half_ticks"]}
    readings = {"one_tick": (old["tick"], tick.ONE_STEP),
                "same_variance": (old["readings"]["same_variance"]["h"], tick.ONE_STEP),
                "measured_jumps": (old["tick"] / 2, law)}
    ksm = {int(d): {"mean": r["mean_mid_changes"], "flag_mean_below_1": r["ksm_flag"]}
           for d, r in old["by_delay"].items()}
    new = ti.by_delay(old["sigma_per_sqrt_s"], old["delta"], old["mu_buy_per_s"], old["lam_per_s"], readings, ksm,
                      ("net",), delays=(1, 500), log=False)
    for d in ("1", "500"):
        for k in readings:
            a, b = leaves(new[d]["tick"][k]["net"]), leaves(old["by_delay"][d]["tick"][k])
            assert a.keys() == b.keys()
            for key in a:
                assert a[key] == pytest.approx(b[key], rel=1e-12, abs=1e-15), key
        assert new[d]["brownian"] == old["by_delay"][d]["brownian"]


@pytest.mark.skipif(not V4.exists(), reason="no build_inputs_v4")
def test_draw_row_carries_both_slot_models():
    v4 = json.loads(next(V4.glob("2026-10-01_SPELLUSDT.json")).read_text())
    res = tick_draw.one(v4)
    row = res["by_delay"]["500"]["tick"]["measured_jumps"]
    assert set(row) == {"path", "net"}
    law = {k: c for k, c in v4["jump_law_half_ticks"]}
    for m in ("path", "net"):
        s = tick.solve(v4["tick"] / 2, v4["delta"], v4["mu_buy_per_s"], v4["lam_per_s"], 0.5, 10.0, law, slots=m)
        assert row[m]["lc"] == s.lc
