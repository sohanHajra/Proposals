"""Checks that the frozen code is the frozen code.

01's code (01-signal-to-fill/src) is compared with tag v0.1-signal-to-fill as code, not as bytes.
Each .py file is parsed, every docstring is taken out (module, class and function), and the parsed
trees are compared. Comments never reach the parsed tree. So a docstring or comment fix passes,
and any change to what the code does fails, down to one token. The set of .py files has to be the
same too. This is needed because 01's replay.py docstring was corrected after the tag (bd3a4f8,
2026-12-03) without any change to the code, and a byte check would refuse every forward day.

The copy of 01.b's code in src/s2fc is compared with tag v0.1-signal-cost-confirm byte for byte,
with only the package name s2fb replaced by s2fc. The files that differ and the new files are
listed below, and the check fails if the list is not exactly that.
"""
import ast
import subprocess
from pathlib import Path

from .paths import REPO, ROOT, S2F_TAG, S2FB_TAG

S2F_DIR = "01-signal-to-fill/src"
S2FB_DIR = "01b-signal-cost-confirm/src/s2fb"

# files of s2fc that differ from 01.b's s2fb at its tag, and why
CHANGED = {
    "days.py": "the forward days and reserves, and the date check",
    "guard.py": "says 01.c instead of 01.b in two messages",
    "paths.py": "01.c's own folders, and where the repo is while the folder is drafted outside it",
    "run.py": "forward day checks, reserves, the book check, the start of data rule and the new units",
    "verdict.py": "the 01.c verdict rule",
}
# files that are new in s2fc
NEW = {
    "frozen.py": "these checks",
    "rules.py": "crossed book guard and the start of data rule",
    "unfilled.py": "five level width penalty and full fills subset",
    "buckets.py": "signal strength buckets (secondary)",
    "markout.py": "net value markout (secondary)",
    "identity.py": "C1 on 2026-09-01 against 01.b's stored build result",
    "power.py": "the power simulation behind the 8 days",
}


def _git(*args):
    r = subprocess.run(["git", "-C", str(REPO), *args], capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {r.stderr.decode().strip()}")
    return r.stdout


def strip_docstrings(tree):
    """Remove the docstring of the module and of every class and function, in place."""
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            b = node.body
            if b and isinstance(b[0], ast.Expr) and isinstance(b[0].value, ast.Constant) \
                    and isinstance(b[0].value.value, str):
                node.body = b[1:] or [ast.Pass()]
    return tree


def code_form(source):
    """The parsed code with docstrings and comments taken out, as a string to compare."""
    return ast.dump(strip_docstrings(ast.parse(source)), include_attributes=False)


def same_code(a, b):
    return code_form(a) == code_form(b)


def s2f_check(tag=S2F_TAG, src_dir=None):
    """Compare every .py file of 01's src with the tag as code. Returns a dict, ok is True only if
    the file sets match and every file has the same code."""
    src_dir = Path(src_dir) if src_dir else REPO / S2F_DIR
    tagged = [p for p in _git("ls-tree", "-r", "--name-only", tag, S2F_DIR).decode().split() if p.endswith(".py")]
    tag_rel = {p[len(S2F_DIR) + 1:] for p in tagged}
    here_rel = {str(p.relative_to(src_dir)) for p in src_dir.rglob("*.py") if "__pycache__" not in p.parts}
    out = dict(tag=tag, only_in_tag=sorted(tag_rel - here_rel), only_here=sorted(here_rel - tag_rel),
               code_differs=[], text_differs_code_same=[])
    for rel in sorted(tag_rel & here_rel):
        a = _git("show", f"{tag}:{S2F_DIR}/{rel}").decode()
        b = (src_dir / rel).read_text()
        if a == b:
            continue
        if same_code(a, b):
            out["text_differs_code_same"].append(rel)
        else:
            out["code_differs"].append(rel)
    out["ok"] = not (out["only_in_tag"] or out["only_here"] or out["code_differs"])
    return out


def copy_check(tag=S2FB_TAG, pkg_dir=None):
    """Compare src/s2fc with 01.b's s2fb at its tag, bytes with s2fb replaced by s2fc."""
    pkg_dir = Path(pkg_dir) if pkg_dir else ROOT / "src" / "s2fc"
    tagged = {Path(p).name for p in _git("ls-tree", "--name-only", f"{tag}:{S2FB_DIR}").decode().split()}
    here = {p.name for p in pkg_dir.glob("*.py")}
    differ = []
    for name in sorted(tagged & here):
        want = _git("show", f"{tag}:{S2FB_DIR}/{name}").replace(b"s2fb", b"s2fc")
        if (pkg_dir / name).read_bytes() != want:
            differ.append(name)
    out = dict(tag=tag, differ=differ, new=sorted(here - tagged), missing=sorted(tagged - here))
    out["ok"] = set(differ) == set(CHANGED) and set(out["new"]) == set(NEW) and not out["missing"]
    return out
