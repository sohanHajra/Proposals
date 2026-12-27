import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import symbol_draw as sd  # noqa: E402


def row(n, r, err=""):
    return {"n_updates": str(n), "r_100ms": str(r), "error": err}


def test_eligible_needs_both_days_and_no_error():
    d1 = {"A": row(60_000, 0.1), "B": row(49_999, 0.2), "C": row(70_000, 0.3), "D": row(80_000, 0.4, "failed")}
    d2 = {"A": row(50_000, 0.3), "B": row(90_000, 0.2), "C": row(70_000, 0.5), "D": row(80_000, 0.4), "E": row(1e6, 1)}
    r = sd.eligible([d1, d2])
    assert r == pytest.approx({"A": 0.2, "C": 0.4})
    assert sd.eligible([d1, d2], exclude=["C"]) == pytest.approx({"A": 0.2})


def test_cut_sizes():
    order = [str(i) for i in range(599)]
    f = sd.cut(order, "front")
    b = sd.cut(order, "back")
    assert [len(g) for g in f] == [60] * 9 + [59]
    assert [len(g) for g in b] == [59] + [60] * 9
    assert sum(f, []) == order and sum(b, []) == order
    assert [len(g) for g in sd.cut([str(i) for i in range(600)], "back")] == [60] * 10


def test_draw_is_fixed_by_seed_and_inside_groups():
    groups = sd.cut([f"S{i:03d}" for i in range(599)], "front")
    a, b = sd.draw(groups), sd.draw(groups)
    assert a == b
    for g, pk in zip(groups, a):
        assert len(pk) == 6 and len(set(pk)) == 6 and set(pk) <= set(g)
    assert sd.draw(groups, seed=1) != a


def test_ranking_breaks_ties_by_name():
    assert sd.ranked({"B": 0.1, "A": 0.1, "C": 0.05}) == ["C", "A", "B"]
