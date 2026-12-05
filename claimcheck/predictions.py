"""Predictions written before results, read from git history.

Any PREDICTIONS.md inside a proposal (at any depth, hidden folders skipped) must be first committed
in a strict ancestor of the commit that first added each file under its sibling results/ folder.
A results file not committed yet counts as arriving now. Once the first of those results is
committed, later changes to PREDICTIONS.md must sit under a Deviations heading, as for a
preregistration.
"""

from dataclasses import dataclass, field
from pathlib import Path

from .prereg import (EMPTY_TREE, TestFile, _git, _show, candidate_files, diff_edits, first_commit,
                     is_ancestor, repo_top)

PREDICTIONS_FILE = "PREDICTIONS.md"


@dataclass
class PredictionsReport:
    path: str                                       # relative to the proposal folder
    commit: object = None
    results: list = field(default_factory=list)
    early: list = field(default_factory=list)
    edits: list = field(default_factory=list)
    problems: list = field(default_factory=list)

    @property
    def failures(self):
        return len(self.problems) + len(self.early) + len(self.edits)


def find_predictions(root):
    root = Path(root)
    out = []
    for p in sorted(root.rglob(PREDICTIONS_FILE)):
        rel = p.relative_to(root)
        if not any(part.startswith(".") for part in rel.parts):
            out.append(rel.as_posix())
    return out


def check_predictions(root):
    root = Path(root)
    found = find_predictions(root)
    if not found:
        return []
    top = repo_top(root)
    reports = []
    if top is None:
        for rel in found:
            r = PredictionsReport(rel)
            r.problems.append(f"{root} is not inside a git repository, so the order can't be checked")
            reports.append(r)
        return reports
    prefix, files = candidate_files(top, root)
    for rel in found:
        rep = PredictionsReport(rel)
        reports.append(rep)
        folder = rel.rsplit("/", 1)[0] + "/" if "/" in rel else ""
        results_dir = folder + "results/"
        rep.commit = first_commit(top, prefix + rel)
        for f in sorted(files):
            if f.startswith(results_dir):
                rep.results.append(TestFile(f, first_commit(top, prefix + f) if files[f] else None))
        if rep.commit is None:
            if rep.results:
                rep.problems.append(f"{rel} is not committed but {results_dir} has files")
            continue
        for tf in rep.results:
            if tf.commit is not None and (tf.commit.sha == rep.commit.sha
                                          or not is_ancestor(top, rep.commit.sha, tf.commit.sha)):
                rep.early.append(tf)
        committed = [t for t in rep.results if t.commit is not None]
        if rep.early or not rep.results:
            continue
        edits = []
        if committed:
            lock = committed[0]
            for t in committed[1:]:
                if is_ancestor(top, t.commit.sha, lock.commit.sha):
                    lock = t
            for sha in _git(top, "log", "--reverse", "--format=%H", "--", prefix + rel).stdout.split():
                if not is_ancestor(top, lock.commit.sha, sha):
                    continue
                parent = _git(top, "rev-parse", "--verify", "--quiet", f"{sha}^", check=False).stdout.strip()
                diff = _git(top, "diff", "-U0", parent or EMPTY_TREE, sha, "--", prefix + rel).stdout
                edits += diff_edits(diff, _show(top, parent, prefix + rel) if parent else "",
                                    _show(top, sha, prefix + rel), sha[:7])
        diff = _git(top, "diff", "-U0", "HEAD", "--", prefix + rel, check=False).stdout
        if diff:
            edits += diff_edits(diff, _show(top, "HEAD", prefix + rel), (root / rel).read_text(encoding="utf-8"),
                                "working tree")
        rep.edits = [e for e in edits if not e.ok]
    return reports
