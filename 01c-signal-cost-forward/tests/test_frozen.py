"""The frozen code checks. 01's code against its tag as code, and the s2fc copy against 01.b's tag."""
import subprocess
from pathlib import Path

import pytest

from s2fc import frozen
from s2fc.paths import REPO, S2F_TAG

# exactly the files of s2fc that differ from 01.b's s2fb at v0.1-signal-cost-confirm, and the new ones
EXPECTED_DIFFER = ["days.py", "guard.py", "paths.py", "run.py", "verdict.py"]
EXPECTED_NEW = ["buckets.py", "frozen.py", "identity.py", "markout.py", "power.py", "rules.py", "unfilled.py"]


def tag_tree(tmp_path):
    """01's src at the tag, written out to a temporary folder."""
    out = tmp_path / "src"
    names = subprocess.run(["git", "-C", str(REPO), "ls-tree", "-r", "--name-only", S2F_TAG, frozen.S2F_DIR],
                           capture_output=True, text=True, check=True).stdout.split()
    for n in names:
        p = out / n[len(frozen.S2F_DIR) + 1:]
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(subprocess.run(["git", "-C", str(REPO), "show", f"{S2F_TAG}:{n}"],
                                     capture_output=True, check=True).stdout)
    return out


def test_copy_differs_from_01b_tag_in_exactly_the_listed_files():
    c = frozen.copy_check()
    assert c["differ"] == EXPECTED_DIFFER
    assert c["new"] == EXPECTED_NEW
    assert c["missing"] == []
    assert c["ok"]
    assert sorted(frozen.CHANGED) == EXPECTED_DIFFER and sorted(frozen.NEW) == EXPECTED_NEW


def test_s2f_as_it_is_now_passes():
    """main differs from the tag only by the replay.py docstring (bd3a4f8)."""
    c = frozen.s2f_check()
    assert c["ok"], c
    assert c["code_differs"] == []


def test_s2f_at_the_tag_passes(tmp_path):
    c = frozen.s2f_check(src_dir=tag_tree(tmp_path))
    assert c["ok"] and c["text_differs_code_same"] == [] and c["code_differs"] == []


def test_docstring_and_comment_change_passes(tmp_path):
    src = tag_tree(tmp_path)
    p = src / "s2f" / "replay.py"
    s = p.read_text()
    s = s.replace('"""Event driven replay', '"""A different module docstring. Event driven replay', 1)
    s = s.replace('    Returns -1 when nothing has been seen yet."""', '    Returns -1 when nothing has been seen yet. Changed."""', 1)
    s = s.replace("    side = \"right\" if tie_after else \"left\"\n",
                  "    # a new comment\n    side = \"right\" if tie_after else \"left\"  # and another\n", 1)
    assert s != p.read_text()
    p.write_text(s)
    c = frozen.s2f_check(src_dir=src)
    assert c["ok"], c
    assert c["text_differs_code_same"] == ["s2f/replay.py"]


@pytest.mark.parametrize("old,new", [
    ('side = "right" if tie_after else "left"', 'side = "left" if tie_after else "left"'),
    ("np.searchsorted(book.ts, t, side=side) - 1", "np.searchsorted(book.ts, t, side=side) - 2"),
])
def test_one_token_logic_change_fails(tmp_path, old, new):
    src = tag_tree(tmp_path)
    p = src / "s2f" / "replay.py"
    s = p.read_text()
    assert s.count(old) == 1
    p.write_text(s.replace(old, new))
    c = frozen.s2f_check(src_dir=src)
    assert not c["ok"]
    assert c["code_differs"] == ["s2f/replay.py"]


def test_a_string_that_is_not_a_docstring_still_counts():
    a = 'def f():\n    """doc"""\n    return "x"\n'
    assert frozen.same_code(a, 'def f():\n    """other"""\n    return "x"\n')
    assert not frozen.same_code(a, 'def f():\n    """doc"""\n    return "y"\n')


def test_added_or_removed_file_fails(tmp_path):
    src = tag_tree(tmp_path)
    (src / "s2f" / "extra.py").write_text("x = 1\n")
    assert not frozen.s2f_check(src_dir=src)["ok"]
    (src / "s2f" / "extra.py").unlink()
    (src / "s2f" / "jumps.py").unlink()
    assert not frozen.s2f_check(src_dir=src)["ok"]
