"""Provenance stamps on results files, read against data/MANIFEST.md and git history.

A results JSON may carry a top level "provenance" object with the code commit it was made at and
the hash of every data file it read. Every version of a stamped file is checked, following renames,
with the commit that brought that version in (the working tree counts as now):

1. every input hash appears whole on a manifest line that also names the input's file, outside any
   section or line marked rejected, superseded, withdrawn or similar (the proposal's
   data/MANIFEST.md unless the input names another MANIFEST.md),
2. the first commit where the manifest holds such a line is a strict ancestor of the version's commit,
3. code_commit is the version's commit or an ancestor of it,
4. a version whose values differ from the last stamped version carries a new stamp.

Files a strict line names that are not JSON can't carry a stamp. Each later version of one must come
in with a sibling results JSON whose new stamp lists its sha256 under "outputs".

Data files are never opened. Files with no stamp only warn, unless claimcheck_provenance.txt
names them.
"""

import fnmatch
import hashlib
import json
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

from .prereg import Commit, _git, candidate_files, is_ancestor, repo_top

STAMP_KEY = "provenance"
MANIFEST = "data/MANIFEST.md"
STRICT_FILE = "claimcheck_provenance.txt"
HASH_LEN = {"sha256": 64, "md5": 32}
HEX = re.compile(r"^[0-9a-fA-F]+$")
DIRTY = "+changes"
NULL_BLOB = "0" * 40
# words that take a manifest line, or every line under a heading, out of use
DEAD = re.compile(r"\b(reject(ed|s)?|supersed(ed|es)|withdrawn|withdrew|retracted|void(ed)?|invalid(ated)?|"
                  r"discarded|obsolete|struck|do not use)\b", re.I)
HEADING = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")


@dataclass
class Stamped:
    path: str                  # relative to the proposal folder
    commit: object = None      # first commit of the results file, None when not committed
    code: str = ""             # short sha of code_commit once resolved
    inputs: int = 0
    versions: int = 1
    warnings: list = field(default_factory=list)
    problems: list = field(default_factory=list)


@dataclass
class ProvenanceReport:
    results: int = 0                                # results JSON files looked at
    stamped: list = field(default_factory=list)
    unstamped: list = field(default_factory=list)
    required: list = field(default_factory=list)    # unstamped files the strict list names
    binaries: list = field(default_factory=list)    # files a strict line names that can't hold a stamp
    patterns: list = field(default_factory=list)
    problems: list = field(default_factory=list)

    @property
    def failures(self):
        return (len(self.problems) + len(self.required) + sum(len(s.problems) for s in self.stamped)
                + sum(len(b.problems) for b in self.binaries))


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


@dataclass
class Version:
    commit: object      # Commit, or None for the working tree
    path: str           # repo path at that version
    blob: str           # git blob id, "" for the working tree
    data: bytes


def versions(top, relpath, tracked):
    """Every version of relpath that changed its bytes, oldest first, through renames, plus the
    working tree when it differs from the last commit."""
    out = []
    if tracked:
        log = _git(top, "log", "--follow", "-M", "--no-abbrev", "--raw", "--format=%x01%H %cI", "--", relpath).stdout
        for chunk in log.split("\x01")[1:]:
            lines = chunk.strip("\n").split("\n")
            sha, date = lines[0].split(" ", 1)
            for line in lines[1:]:
                if not line.startswith(":"):
                    continue
                meta, *paths = line.split("\t")
                _, _, old, new, status = meta.split()
                if status.startswith("D") or new == NULL_BLOB or new == old:
                    continue
                out.append((Commit(sha, date), paths[-1], new))
                break
        out.reverse()
        out = [Version(c, p, b, _blob(top, b)) for c, p, b in out]
    f = top / relpath
    if f.is_file():
        now = f.read_bytes()
        if not out or now != out[-1].data:
            out.append(Version(None, relpath, "", now))
    return out


def _blob(top, blob):
    return subprocess.run(["git", "-C", str(top), "cat-file", "blob", blob], capture_output=True, check=True).stdout


def parse(data):
    """(values without the stamp, stamp or None) for one version's bytes."""
    try:
        obj = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        return data, None
    if isinstance(obj, dict) and STAMP_KEY in obj:
        obj = dict(obj)
        stamp = obj.pop(STAMP_KEY)
        return obj, stamp
    return obj, None


def name_in(line, name):
    return re.search(rf"(?<![A-Za-z0-9._-]){re.escape(name)}(?![A-Za-z0-9._-])", line) is not None


def row_status(text, digest, name):
    """How the manifest text holds a hash for a file: ok, dead, other or absent, and the hash as written."""
    hash_re = re.compile(rf"(?<![0-9a-fA-F]){re.escape(digest)}(?![0-9a-fA-F])", re.I)
    stack = []
    best, written = "absent", None
    rank = {"absent": 0, "other": 1, "dead": 2, "ok": 3}
    for line in text.splitlines():
        h = HEADING.match(line)
        if h:
            level = len(h.group(1))
            while stack and stack[-1][0] >= level:
                stack.pop()
            stack.append((level, bool(DEAD.search(h.group(2)))))
            continue
        m = hash_re.search(line)
        if m is None:
            continue
        if not name_in(line.replace("~~", ""), name):
            status = "other"
        elif any(dead for _, dead in stack) or DEAD.search(line) or "~~" in line:
            status = "dead"
        else:
            status = "ok"
        if rank[status] > rank[best]:
            best, written = status, m.group(0)
    return best, written


class Manifests:
    """Manifest text, now and at each commit that touched it, cached per run."""

    def __init__(self, top):
        self.top = top
        self.text = {}
        self.history = {}
        self.ok = {}

    def _history(self, path):
        if path not in self.history:
            shas = _git(self.top, "log", "--reverse", "--format=%H", "--", path).stdout.split()
            self.history[path] = [(sha, _git(self.top, "show", f"{sha}:{path}", check=False).stdout) for sha in shas]
        return self.history[path]

    def lookup(self, path, digest, name):
        """(status in the manifest as it stands, hash as written, commits whose manifest holds a good row)."""
        if path not in self.text:
            f = self.top / path
            self.text[path] = f.read_text(encoding="utf-8") if f.is_file() else None
        text = self.text[path]
        if text is None:
            raise FileNotFoundError(path)
        status, written = row_status(text, digest, name)
        if status != "ok":
            return status, written, []
        key = (path, digest.lower(), name)
        if key not in self.ok:
            self.ok[key] = [sha for sha, t in self._history(path) if row_status(t, digest, name)[0] == "ok"]
        return status, written, self.ok[key]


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
        if not isinstance(inp.get("file"), str) or not inp["file"].strip():
            s.problems.append(f"{name} has no file name, so no manifest row can be matched to it")
            continue
        base = Path(inp["file"].strip()).name
        if not hashes:
            s.problems.append(f"{name} has no sha256 or md5")
            continue
        mrel = inp.get("manifest", MANIFEST)
        if Path(mrel).name != Path(MANIFEST).name:
            s.problems.append(f"{name} names {mrel} as its manifest, which is not a {Path(MANIFEST).name}")
            continue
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
                status, written, good = manifests.lookup(mpath, digest, base)
            except FileNotFoundError:
                s.problems.append(f"{name} {short} is checked against {mrel}, which does not exist")
                continue
            if status == "absent":
                s.problems.append(f"{name} {short} is not in {mrel}")
            elif status == "other":
                s.problems.append(f"{name} {short} is in {mrel} only on a line that names another file")
            elif status == "dead":
                s.problems.append(f"{name} {short} is in {mrel} only on a line marked rejected or superseded")
            elif not good:
                s.problems.append(f"{name} {short} is in {mrel} but that row is not committed")
            elif commit is not None and not any(g != commit.sha and is_ancestor(top, g, commit.sha) for g in good):
                when = "in the same commit as" if good[0] == commit.sha else "after"
                s.problems.append(f"{name} {short} row in {mrel} came {when} the results ({good[0][:7]})")
    return s


def check_versions(top, root, rel, vers, strict, manifests):
    """Check every stamped version of one results JSON. Returns a Stamped for the file."""
    first = vers[0].commit if vers else None
    out = Stamped(rel, first, versions=len(vers))
    last_values, last_stamp = None, None
    for v in vers:
        where = f"the version from {v.commit.short}" if v.commit else "the uncommitted version"
        values, stamp = parse(v.data)
        if stamp is None:
            if strict and v is not vers[-1]:
                out.problems.append(f"{where} has no stamp, and {STRICT_FILE} says it needs one")
            continue
        if last_stamp is not None and stamp == last_stamp:
            if values != last_values:
                out.problems.append(f"{where} changed the values with the stamp left as it was")
            last_values = values
            continue
        s = check_stamp(top, root, rel, stamp, v.commit, manifests)
        tag = "" if v is vers[-1] else f"{where}: "
        out.problems += [tag + p for p in s.problems]
        out.warnings += [tag + w for w in s.warnings if tag + w not in out.warnings]
        out.code, out.inputs = s.code, s.inputs
        last_values, last_stamp = values, stamp
    return out


def check_binary(top, prefix, rel, vers, readable):
    """A strict file that can't carry a stamp. Each version after the first needs a sibling results
    JSON changed with it whose stamp lists its sha256 under outputs."""
    b = Stamped(rel, vers[0].commit if vers else None, versions=len(vers))
    for v in vers[1:]:
        digest = hashlib.sha256(v.data).hexdigest()
        base = Path(v.path).name
        folder = Path(v.path).parent.as_posix()
        if v.commit:
            changed = _git(top, "diff-tree", "--no-commit-id", "-r", "--name-only", v.commit.sha, "--",
                           folder).stdout.split()
            sibs = [(c, _git(top, "show", f"{v.commit.sha}:{c}", check=False).stdout.encode())
                    for c in changed if c.endswith(".json")]
        else:
            changed = _git(top, "diff", "--name-only", "HEAD", "--", folder).stdout.split()
            changed += _git(top, "ls-files", "--others", "--exclude-standard", "--", folder).stdout.split()
            sibs = [(c, (top / c).read_bytes()) for c in changed if (top / c).is_file()]
        found = False
        for c, data in sibs:
            if Path(c).parent.as_posix() != folder or not c.endswith(".json") or not c.startswith(prefix):
                continue
            if not readable(c[len(prefix):]):
                continue
            _, stamp = parse(data)
            outs = stamp.get("outputs", []) if isinstance(stamp, dict) else []
            for o in outs if isinstance(outs, list) else []:
                if (isinstance(o, dict) and Path(str(o.get("file", ""))).name == base
                        and str(o.get("sha256", "")).lower() == digest):
                    found = True
        if not found:
            where = f"changed in {v.commit.short}" if v.commit else "has uncommitted changes"
            b.problems.append(f"{where}, and no results JSON beside it changed with it and lists its sha256 "
                              f"{digest[:12]} under outputs")
    return b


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
    def readable(rel):
        strict = any(fnmatch.fnmatch(rel, p) for p in rep.patterns)
        return is_results_json(rel) or (strict and rel.endswith(".json"))

    for rel in sorted(files):
        strict = any(fnmatch.fnmatch(rel, p) for p in rep.patterns)
        if strict and not rel.endswith(".json"):
            vers = versions(top, prefix + rel, files[rel])
            if vers:
                rep.binaries.append(check_binary(top, prefix, rel, vers, readable))
            continue
        if not readable(rel):
            continue
        rep.results += 1
        try:
            data = json.loads((root / rel).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            data = None
        stamp = data.get(STAMP_KEY) if isinstance(data, dict) else None
        if stamp is None:
            if strict:
                rep.required.append(rel)
            else:
                rep.unstamped.append(rel)
            continue
        vers = versions(top, prefix + rel, files[rel])
        rep.stamped.append(check_versions(top, root, rel, vers, strict, manifests))
    return rep
