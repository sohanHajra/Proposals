"""The second version check on 01's code, written 2026-12-03.

It runs only after the byte for byte check (s2fb.run.s2f_unchanged) has failed. It parses each 01
module that differs from the tag with Python's ast, drops docstrings, and compares what is left.
Comments are not in the parse tree at all. Everything else counts as a change, including a moved
string, a renamed variable, an added or removed file, a file that isn't Python and any uncommitted
edit, and any of those refuses the run as before.
"""
import ast
import subprocess

SRC = "01-signal-to-fill/src"
BYTES_MATCH = "bytes match {tag}"
LOGIC_MATCH = "logic matches {tag}, bytes differ"


def _git(repo, *args):
    r = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {r.stderr.strip()}")
    return r.stdout


def _drop_docstrings(tree):
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            body = node.body
            if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) \
                    and isinstance(body[0].value.value, str):
                node.body = body[1:]
    return tree


def logic_dump(text):
    """The parse tree without docstrings, as text. Raises SyntaxError if it doesn't parse."""
    return ast.dump(_drop_docstrings(ast.parse(text)), include_attributes=False)


def compare(repo, tag):
    """Returns (ok, reason, files, commit). ok is True only if every differing file is a Python file
    present in both the tag and the last commit, with the same parse tree once docstrings are gone."""
    if _git(repo, "status", "--porcelain", "--untracked-files=all", "--", SRC).strip():
        return False, "01 src has uncommitted or untracked changes", [], None
    commit = _git(repo, "log", "-1", "--format=%H", "--", SRC).strip()
    files = []
    for line in _git(repo, "diff", "--name-status", "--no-renames", tag, "HEAD", "--", SRC).splitlines():
        status, path = line.split("\t", 1)
        files.append(path)
        if status != "M":
            return False, f"{path} is added, deleted or changed in type ({status})", files, commit
        if not path.endswith(".py"):
            return False, f"{path} is not a Python file", files, commit
        try:
            old = logic_dump(_git(repo, "show", f"{tag}:{path}"))
            new = logic_dump(_git(repo, "show", f"HEAD:{path}"))
        except SyntaxError as e:
            return False, f"{path} does not parse ({e})", files, commit
        if old != new:
            return False, f"{path} differs in more than docstrings", files, commit
    if not files:
        return False, "no file differs in the last commit, so the bytes differ only outside it", files, commit
    return True, "", files, commit
