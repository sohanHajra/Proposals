"""The two version checks on 01's code (2026-12-03). The byte for byte check runs first. The logic
check runs only when it fails, and lets a run through only when the parse trees match without
docstrings. These tests build a small git copy of 01's src at the real tag, then edit it."""
import ast
import json
import re
import subprocess
import tarfile
import io

import pytest

from s2fb import run, logic_check
from s2fb.guard import Refused
from s2fb.paths import REPO, S2F_TAG

SRC = logic_check.SRC


def git(cwd, *args):
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=cwd,
                          check=True, capture_output=True, text=True).stdout


@pytest.fixture
def copy_at_tag(tmp_path, monkeypatch):
    """A git repo holding 01's src exactly as it is at the tag, tagged with the same name."""
    blob = subprocess.run(["git", "archive", S2F_TAG, SRC], cwd=REPO, check=True, capture_output=True).stdout
    tarfile.open(fileobj=io.BytesIO(blob)).extractall(tmp_path, filter="data")
    git(tmp_path, "init", "-q")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-qm", "tag copy")
    git(tmp_path, "tag", S2F_TAG)
    monkeypatch.setattr(run, "REPO", tmp_path)
    return tmp_path


def commit(repo, path, text):
    (repo / path).write_text(text)
    git(repo, "commit", "-qam", "edit")


def test_tag_bytes_pass_the_strict_check(copy_at_tag):
    assert run.s2f_unchanged()
    assert run.s2f_check("2026-01-14") == {"s2f_check": f"bytes match {S2F_TAG}"}


def test_current_main_passes_through_the_logic_check(copy_at_tag):
    path = f"{SRC}/s2f/replay.py"
    commit(copy_at_tag, path, git(REPO, "show", f"HEAD:{path}"))
    assert not run.s2f_unchanged()
    c = run.s2f_check("2026-01-14")
    assert c["s2f_check"] == f"logic matches {S2F_TAG}, bytes differ"
    assert c["s2f_files_differing"] == [path]
    assert c["s2f_commit"] == git(copy_at_tag, "rev-parse", "HEAD").strip()


def test_the_real_repo_today():
    """On the repo itself, 01 differs from the tag only in replay.py's docstring."""
    if subprocess.run(["git", "diff", "--quiet", S2F_TAG, "--", SRC], cwd=REPO).returncode == 0:
        pytest.skip("01 src matches the tag byte for byte")
    ok, reason, files, commit_ = logic_check.compare(REPO, S2F_TAG)
    assert ok, reason
    assert files == [f"{SRC}/s2f/replay.py"]


def test_a_docstring_only_edit_passes(copy_at_tag):
    path = f"{SRC}/s2f/taker.py"
    text = (copy_at_tag / path).read_text()
    tree = ast.parse(text)
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and ast.get_docstring(n))
    doc = ast.get_docstring(fn, clean=False)
    assert text.count(doc) == 1
    commit(copy_at_tag, path, text.replace(doc, doc + " A sentence added for the test."))
    assert run.s2f_check("2026-01-14")["s2f_check"] == f"logic matches {S2F_TAG}, bytes differ"


def test_a_comment_only_edit_passes(copy_at_tag):
    path = f"{SRC}/s2f/signals.py"
    commit(copy_at_tag, path, (copy_at_tag / path).read_text() + "\n# a comment added for the test\n")
    assert run.s2f_check("2026-01-14")["s2f_check"] == f"logic matches {S2F_TAG}, bytes differ"


def _one_token(text):
    """Change the first < in code (not in a string) to <=."""
    lines = text.splitlines(keepends=True)
    tree = ast.parse(text)
    for node in ast.walk(tree):
        if isinstance(node, ast.Compare) and isinstance(node.ops[0], ast.Lt):
            ln = lines[node.lineno - 1]
            i = ln.index(" < ", node.col_offset)
            lines[node.lineno - 1] = ln[:i] + " <= " + ln[i + 3:]
            return "".join(lines)
    raise AssertionError("no < found")


def test_a_one_token_logic_change_is_refused(copy_at_tag):
    path = f"{SRC}/s2f/replay.py"
    commit(copy_at_tag, path, _one_token((copy_at_tag / path).read_text()))
    with pytest.raises(Refused, match="differs in more than docstrings"):
        run.s2f_check("2026-01-14")


def test_logic_change_alongside_docstring_change_is_refused(copy_at_tag):
    path = f"{SRC}/s2f/replay.py"
    text = git(REPO, "show", f"HEAD:{path}")
    commit(copy_at_tag, path, _one_token(text))
    with pytest.raises(Refused):
        run.s2f_check("2026-01-14")


def test_moved_string_and_new_file_and_uncommitted_edits_are_refused(copy_at_tag):
    path = f"{SRC}/s2f/replay.py"
    text = (copy_at_tag / path).read_text()
    (copy_at_tag / path).write_text(text + "\n")
    with pytest.raises(Refused, match="uncommitted"):
        run.s2f_check("2026-01-14")
    git(copy_at_tag, "checkout", "--", path)
    commit(copy_at_tag, path, text + '\n"""a string that is not a docstring"""\n')
    with pytest.raises(Refused, match="differs in more than docstrings"):
        run.s2f_check("2026-01-14")
    git(copy_at_tag, "reset", "-q", "--hard", S2F_TAG)
    (copy_at_tag / SRC / "s2f" / "extra.py").write_text("X = 1\n")
    git(copy_at_tag, "add", "-A")
    git(copy_at_tag, "commit", "-qm", "new file")
    with pytest.raises(Refused, match="added, deleted"):
        run.s2f_check("2026-01-14")


def test_build_day_is_not_refused_but_records_what_it_found(copy_at_tag):
    path = f"{SRC}/s2f/replay.py"
    commit(copy_at_tag, path, _one_token((copy_at_tag / path).read_text()))
    c = run.s2f_check("2026-09-01")
    assert c["s2f_check"].startswith(f"differs from {S2F_TAG}, not required on the build day")


def test_runner_writes_the_check_into_the_result_file(copy_at_tag, tmp_path, monkeypatch):
    path = f"{SRC}/s2f/replay.py"
    commit(copy_at_tag, path, git(REPO, "show", f"HEAD:{path}"))
    out = tmp_path / "results"
    monkeypatch.setattr(run, "RESULTS", out)
    monkeypatch.setattr(run, "md5_ok", lambda *a: True)
    monkeypatch.setattr(run, "do_unit", lambda *a: {"x": 1})
    run.run_next("cryptostruct", "BTCUSDT", "2026-01-14")
    d = json.loads((out / "test" / "cryptostruct_BTCUSDT_2026-01-14" / "convert_tt.json").read_text())
    assert d["s2f_check"] == f"logic matches {S2F_TAG}, bytes differ"
    assert d["s2f_files_differing"] == [path]


def _doc_reads(folder):
    """Every place a module under folder reads __doc__, as (file, line, kind)."""
    found = []
    for f in sorted(folder.rglob("*.py")):
        tree = ast.parse(f.read_text())
        usage = {id(a) for n in ast.walk(tree) if isinstance(n, ast.Call) and getattr(n.func, "id", None) == "print"
                 for a in n.args if isinstance(a, ast.Name) and a.id == "__doc__" and len(n.args) == 1}
        for n in ast.walk(tree):
            if isinstance(n, ast.Attribute) and n.attr == "__doc__":
                found.append((f.name, n.lineno, "attribute"))
            elif isinstance(n, ast.Name) and n.id == "__doc__" and id(n) not in usage:
                found.append((f.name, n.lineno, "name"))
            elif isinstance(n, ast.Call) and getattr(n.func, "attr", getattr(n.func, "id", None)) == "getdoc":
                found.append((f.name, n.lineno, "getdoc"))
        if re.search(r"^\s*(import|from)\s+(inspect|pydoc)\b", f.read_text(), re.M):
            found.append((f.name, 0, "imports inspect or pydoc"))
    return found


def test_the_docstring_scan_catches_a_read(tmp_path):
    (tmp_path / "a.py").write_text("def f():\n    return f.__doc__\n")
    (tmp_path / "b.py").write_text("x = __doc__.split()\n")
    assert [k for _, _, k in _doc_reads(tmp_path)] == ["attribute", "name"]


def test_no_01_or_01b_code_reads_docstrings_at_runtime():
    """The only reads allowed are a module printing its own docstring as usage text, which can't
    reach a result."""
    for folder in (REPO / SRC, REPO / "01b-signal-cost-confirm" / "src"):
        assert _doc_reads(folder) == [], folder
