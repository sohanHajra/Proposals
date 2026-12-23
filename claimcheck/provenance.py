"""Provenance stamps on results files, read against data/MANIFEST.md and git history.

A results JSON may carry a top level "provenance" object with the code commit it was made at and
the hash of every data file it read. For each stamped file:

1. every input hash appears in the manifest (the proposal's data/MANIFEST.md unless the input
   names another one),
2. the commit that first added that hash to the manifest is a strict ancestor of the commit that
   first added the results file (a results file not committed yet counts as now),
3. code_commit is in the history and is the results file's first commit or an ancestor of it.

Data files are never opened. Files with no stamp only warn, unless claimcheck_provenance.txt
names them.
"""

import fnmatch
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from .prereg import _git, candidate_files, first_commit, is_ancestor, repo_top

STAMP_KEY = "provenance"
MANIFEST = "data/MANIFEST.md"
STRICT_FILE = "claimcheck_provenance.txt"
HASH_LEN = {"sha256": 64, "md5": 32}
HEX = re.compile(r"^[0-9a-fA-F]+$")
DIRTY = "+changes"


@dataclass
class Stamped:
    path: str                  # relative to the proposal folder
    commit: object = None      # first commit of the results file, None when not committed
    code: str = ""             # short sha of code_commit once resolved
    inputs: int = 0
    warnings: list = field(default_factory=list)
    problems: list = field(default_factory=list)


@dataclass
class ProvenanceReport:
    results: int = 0                                # results JSON files looked at
    stamped: list = field(default_factory=list)
    unstamped: list = field(default_factory=list)
    required: list = field(default_factory=list)    # unstamped files the strict list names
    patterns: list = field(default_factory=list)
    problems: list = field(default_factory=list)

    @property
    def failures(self):
        return len(self.problems) + len(self.required) + sum(len(s.problems) for s in self.stamped)


def load_strict(root):
    f = Path(root) / STRICT_FILE
    if not f.is_file():
        return []
    pats = []
    for line in f.read_text(encoding="utf-8").splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            pats.append(line)
    return pats


def is_results_json(rel):
    parts = rel.split("/")
    return (rel.endswith(".json") and "results" in parts[:-1]
            and not any(p.startswith(".") for p in parts))


def resolve_commit(top, ref):
    p = _git(top, "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}", check=False)
    return p.stdout.strip() if p.returncode == 0 else None


class Manifests:
    """Manifest text and the commit that first brought in each hash, cached per run."""

    def __init__(self, top):
        self.top = top
        self.text = {}
        self.added = {}

    def lookup(self, path, digest):
        """(found text as written, first commit sha or None). found is None if the hash is absent."""
        if path not in self.text:
            f = self.top / path
            self.text[path] = f.read_text(encoding="utf-8") if f.is_file() else None
        text = self.text[path]
        if text is None:
            raise FileNotFoundError(path)
        i = text.lower().find(digest.lower())
        if i < 0:
            return None, None
        written = text[i:i + len(digest)]
        key = (path, written)
        if key not in self.added:
            shas = _git(self.top, "log", "--reverse", "--format=%H", "-S", written, "--", path).stdout.split()
            self.added[key] = shas[0] if shas else None
        return written, self.added[key]


def check_stamp(top, root, rel, stamp, commit, manifests):
    s = Stamped(rel, commit)
    if not isinstance(stamp, dict):
        s.problems.append("provenance is not an object")
        return s

    code = stamp.get("code_commit")
    if not isinstance(code, str) or not code.strip():
        s.problems.append("no code_commit")
    else:
        ref = code.strip()
        if ref.endswith(DIRTY):
            ref = ref[:-len(DIRTY)]
            s.warnings.append(f"code_commit {code} says the code had uncommitted changes")
        full = resolve_commit(top, ref) if HEX.match(ref) else None
        if full is None:
            s.problems.append(f"code_commit {code} is not a commit in this repository")
        else:
            s.code = full[:7]
            target = commit.sha if commit else "HEAD"
            if not is_ancestor(top, full, target):
                where = f"its first commit {commit.short}" if commit else "HEAD"
                s.problems.append(f"code_commit {s.code} is not {where} or an ancestor of it")

    inputs = stamp.get("inputs", [])
    if not isinstance(inputs, list):
        s.problems.append("inputs is not a list")
        return s
    for n, inp in enumerate(inputs):
        if not isinstance(inp, dict):
            s.problems.append(f"input {n} is not an object")
            continue
        name = inp.get("file") or f"input {n}"
        hashes = [(k, str(inp[k])) for k in HASH_LEN if k in inp]
        if not hashes:
            s.problems.append(f"{name} has no sha256 or md5")
            continue
        mrel = inp.get("manifest", MANIFEST)
        try:
            mpath = (root / mrel).resolve().relative_to(top).as_posix()
        except ValueError:
            s.problems.append(f"{name} names a manifest outside the repository ({mrel})")
            continue
        s.inputs += 1
        for kind, digest in hashes:
            short = f"{kind} {digest[:12]}"
            if len(digest) != HASH_LEN[kind] or not HEX.match(digest):
                s.problems.append(f"{name} {kind} is not a {HASH_LEN[kind]} character hex digest")
                continue
            try:
                written, added = manifests.lookup(mpath, digest)
            except FileNotFoundError:
                s.problems.append(f"{name} {short} checked against {mrel}, which does not exist")
                continue
            if written is None:
                s.problems.append(f"{name} {short} is not in {mrel}")
            elif added is None:
                s.problems.append(f"{name} {short} is in {mrel} but that row is not committed")
            elif commit is not None and (added == commit.sha or not is_ancestor(top, added, commit.sha)):
                when = "in the same commit as" if added == commit.sha else "after"
                s.problems.append(f"{name} {short} row in {mrel} came {when} the results ({added[:7]})")
    return s


def check_provenance(root):
    root = Path(root)
    rep = ProvenanceReport()
    top = repo_top(root)
    if top is None:
        for f in sorted(root.rglob("*.json")):
            rel = f.relative_to(root).as_posix()
            if is_results_json(rel) and STAMP_KEY in f.read_text(encoding="utf-8"):
                rep.problems.append(f"{root} is not inside a git repository, so provenance can't be checked")
                break
        return rep
    rep.patterns = load_strict(root)
    prefix, files = candidate_files(top, root)
    manifests = Manifests(top)
    for rel in sorted(files):
        if not is_results_json(rel):
            continue
        rep.results += 1
        try:
            data = json.loads((root / rel).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            data = None
        stamp = data.get(STAMP_KEY) if isinstance(data, dict) else None
        if stamp is None:
            if any(fnmatch.fnmatch(rel, p) for p in rep.patterns):
                rep.required.append(rel)
            else:
                rep.unstamped.append(rel)
            continue
        commit = first_commit(top, prefix + rel) if files[rel] else None
        rep.stamped.append(check_stamp(top, root, rel, stamp, commit, manifests))
    return rep
