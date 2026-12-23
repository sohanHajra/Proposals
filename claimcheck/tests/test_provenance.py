"""Tests for the provenance check. Run from the repo root with `python -m unittest discover claimcheck/tests`."""

import json
import subprocess
import unittest

from claimcheck.provenance import check_provenance
from claimcheck.tests.test_prereg import Repo

SHA_A = "a" * 64
SHA_B = "b" * 64
MD5_C = "c" * 32
GITIGNORE = "data/*\n!data/MANIFEST.md\n"


def manifest(*rows):
    head = "# Data manifest\n\n| File | SHA256 |\n|---|---|\n"
    return head + "".join(f"| {f} | {h} |\n" for f, h in rows)


class TestProvenance(unittest.TestCase):
    def setUp(self):
        self.r = Repo()
        self.r.write(".gitignore", GITIGNORE)
        self.r.write("code.py", "print(1)\n")
        self.r.commit("code")

    def tearDown(self):
        self.r.close()

    def head(self):
        return subprocess.run(["git", "-C", str(self.r.top), "rev-parse", "HEAD"], capture_output=True,
                              text=True, check=True).stdout.strip()

    def results(self, rel, inputs, code=None):
        stamp = {"code_commit": code or self.head()[:7], "inputs": inputs}
        self.r.write(rel, json.dumps({"mean": 1.5, "provenance": stamp}))

    def check(self):
        return check_provenance(self.r.root)

    def problems(self, rep):
        return [p for s in rep.stamped for p in s.problems]

    def test_row_before_results_passes(self):
        self.r.write("data/MANIFEST.md", manifest(("day1.zst", SHA_A)))
        self.r.write("data/day1.zst", "raw bytes never read")
        self.r.commit("manifest")
        self.results("results/run.json", [{"file": "day1.zst", "sha256": SHA_A}])
        self.r.commit("results")
        rep = self.check()
        self.assertEqual(rep.failures, 0, self.problems(rep))
        self.assertEqual(len(rep.stamped), 1)
        self.assertEqual(rep.stamped[0].inputs, 1)

    def test_hash_missing_from_manifest_fails(self):
        self.r.write("data/MANIFEST.md", manifest(("day1.zst", SHA_A)))
        self.r.commit("manifest")
        self.results("results/run.json", [{"file": "day2.zst", "sha256": SHA_B}])
        self.r.commit("results")
        rep = self.check()
        self.assertEqual(rep.failures, 1)
        self.assertIn("is not in data/MANIFEST.md", self.problems(rep)[0])

    def test_row_committed_after_results_fails(self):
        self.r.write("data/MANIFEST.md", manifest(("day1.zst", SHA_A)))
        self.r.commit("manifest")
        self.results("results/run.json", [{"file": "day2.zst", "sha256": SHA_B}])
        self.r.commit("results")
        self.r.append("data/MANIFEST.md", f"| day2.zst | {SHA_B} |\n")
        self.r.commit("late row")
        rep = self.check()
        self.assertEqual(rep.failures, 1)
        self.assertIn("came after the results", self.problems(rep)[0])

    def test_row_in_same_commit_fails(self):
        self.r.write("data/MANIFEST.md", manifest(("day1.zst", SHA_A)))
        self.results("results/run.json", [{"file": "day1.zst", "sha256": SHA_A}])
        self.r.commit("both")
        rep = self.check()
        self.assertEqual(rep.failures, 1)
        self.assertIn("in the same commit as the results", self.problems(rep)[0])

    def test_uncommitted_results_with_committed_row_pass(self):
        self.r.write("data/MANIFEST.md", manifest(("day1.zst", SHA_A)))
        self.r.commit("manifest")
        self.results("results/run.json", [{"file": "day1.zst", "sha256": SHA_A}])
        rep = self.check()
        self.assertEqual(rep.failures, 0, self.problems(rep))
        self.assertIsNone(rep.stamped[0].commit)

    def test_uncommitted_row_fails(self):
        self.r.write("data/MANIFEST.md", manifest(("day1.zst", SHA_A)))
        self.r.commit("manifest")
        self.r.append("data/MANIFEST.md", f"| day2.zst | {SHA_B} |\n")
        self.results("results/run.json", [{"file": "day2.zst", "sha256": SHA_B}])
        rep = self.check()
        self.assertEqual(rep.failures, 1)
        self.assertIn("not committed", self.problems(rep)[0])

    def test_md5_in_manifest_passes(self):
        self.r.write("data/MANIFEST.md", "| File | MD5 |\n|---|---|\n" + f"| day1.zst | {MD5_C.upper()} |\n")
        self.r.commit("manifest")
        self.results("results/run.json", [{"file": "day1.zst", "md5": MD5_C}])
        self.r.commit("results")
        rep = self.check()
        self.assertEqual(rep.failures, 0, self.problems(rep))

    def test_bad_code_commit_fails(self):
        self.r.write("data/MANIFEST.md", manifest(("day1.zst", SHA_A)))
        self.r.commit("manifest")
        self.results("results/run.json", [{"file": "day1.zst", "sha256": SHA_A}], code="1234567")
        self.r.commit("results")
        rep = self.check()
        self.assertEqual(rep.failures, 1)
        self.assertIn("is not a commit", self.problems(rep)[0])

    def test_code_commit_after_results_fails(self):
        self.r.write("data/MANIFEST.md", manifest(("day1.zst", SHA_A)))
        self.r.commit("manifest")
        self.results("results/run.json", [{"file": "day1.zst", "sha256": SHA_A}], code="placeholder")
        self.r.commit("results")
        self.r.write("code.py", "print(2)\n")
        self.r.commit("later code")
        later = self.head()[:7]
        self.r.replace("results/run.json", "placeholder", later)
        self.r.commit("restamp")
        rep = self.check()
        self.assertEqual(rep.failures, 1)
        self.assertIn("or an ancestor of it", self.problems(rep)[0])

    def test_dirty_code_commit_warns(self):
        self.r.write("data/MANIFEST.md", manifest(("day1.zst", SHA_A)))
        self.r.commit("manifest")
        self.results("results/run.json", [{"file": "day1.zst", "sha256": SHA_A}], code=self.head()[:7] + "+changes")
        self.r.commit("results")
        rep = self.check()
        self.assertEqual(rep.failures, 0, self.problems(rep))
        self.assertIn("uncommitted changes", rep.stamped[0].warnings[0])

    def test_other_proposal_manifest(self):
        self.r.write("../01b-other/data/MANIFEST.md", manifest(("day1.zst", SHA_A)))
        self.r.commit("other manifest")
        self.results("results/run.json", [{"file": "day1.zst", "sha256": SHA_A,
                                           "manifest": "../01b-other/data/MANIFEST.md"}])
        self.r.commit("results")
        rep = self.check()
        self.assertEqual(rep.failures, 0, self.problems(rep))

    def test_no_stamp_warns_only(self):
        self.r.write("results/old.json", json.dumps({"mean": 1.5}))
        self.r.commit("old results")
        rep = self.check()
        self.assertEqual(rep.failures, 0)
        self.assertEqual(rep.unstamped, ["results/old.json"])

    def test_strict_no_stamp_fails(self):
        self.r.write("claimcheck_provenance.txt", "# every results file\nresults/*\n")
        self.r.write("results/old.json", json.dumps({"mean": 1.5}))
        self.r.commit("old results")
        rep = self.check()
        self.assertEqual(rep.failures, 1)
        self.assertEqual(rep.required, ["results/old.json"])

    def test_strict_pattern_leaves_other_files_alone(self):
        self.r.write("claimcheck_provenance.txt", "results/arms/*\n")
        self.r.write("results/step0/old.json", json.dumps({"mean": 1.5}))
        self.r.commit("old results")
        rep = self.check()
        self.assertEqual(rep.failures, 0)

    def test_results_in_subfolder_results_are_read(self):
        self.r.write("model-check/results/run.json", json.dumps({"provenance": {"code_commit": "zzz"}}))
        rep = self.check()
        self.assertEqual(rep.results, 1)
        self.assertEqual(rep.failures, 1)


if __name__ == "__main__":
    unittest.main()
