"""Tests for the provenance check. Run from the repo root with `python -m unittest discover claimcheck/tests`."""

import io
import json
import subprocess
import unittest
from contextlib import redirect_stdout

from claimcheck.__main__ import EXIT_FAIL, EXIT_NOTHING_CHECKED, EXIT_PASS, main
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
        self.r.git("checkout", "-q", "-b", "side")
        self.r.write("code.py", "print(2)\n")
        self.r.commit("code on a side branch")
        later = self.head()[:7]
        self.r.git("checkout", "-q", "main")
        self.results("results/run.json", [{"file": "day1.zst", "sha256": SHA_A}], code=later)
        self.r.commit("results")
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

    def test_md5_inside_a_longer_hash_fails(self):
        sha = "0123456789abcdef" * 4
        self.r.write("data/MANIFEST.md", manifest(("day1.zst", sha)))
        self.r.commit("manifest")
        self.results("results/run.json", [{"file": "day2.zst", "md5": sha[16:48]}])
        self.r.commit("results")
        rep = self.check()
        self.assertEqual(rep.failures, 1)
        self.assertIn("is not in data/MANIFEST.md", self.problems(rep)[0])

    def test_row_dated_by_its_own_line_not_an_older_longer_hash(self):
        sha = "0123456789abcdef" * 4
        self.r.write("data/MANIFEST.md", manifest(("day1.zst", sha)))
        self.r.commit("manifest")
        self.results("results/run.json", [{"file": "day2.zst", "md5": sha[:32]}])
        self.r.commit("results")
        self.r.append("data/MANIFEST.md", f"| day2.zst | {sha[:32]} |\n")
        self.r.commit("late row")
        rep = self.check()
        self.assertEqual(rep.failures, 1)
        self.assertIn("came after the results", self.problems(rep)[0])

    def test_manifest_must_be_a_manifest(self):
        self.r.write("NOTES.md", f"hash of day1 {SHA_A}\n")
        self.r.commit("notes")
        self.results("results/run.json", [{"file": "day1.zst", "sha256": SHA_A, "manifest": "NOTES.md"}])
        self.r.commit("results")
        rep = self.check()
        self.assertEqual(rep.failures, 1)
        self.assertIn("not a MANIFEST.md", self.problems(rep)[0])

    def test_rename_keeps_the_first_commit(self):
        self.r.write("data/MANIFEST.md", manifest(("day1.zst", SHA_A)))
        self.r.commit("manifest")
        self.results("results/run.json", [{"file": "day2.zst", "sha256": SHA_B}])
        self.r.commit("results")
        self.r.append("data/MANIFEST.md", f"| day2.zst | {SHA_B} |\n")
        self.r.commit("late row")
        self.r.git("mv", "01-demo/results/run.json", "01-demo/results/run2.json")
        self.r.commit("rename")
        rep = self.check()
        self.assertEqual(rep.failures, 1)
        self.assertIn("came after the results", self.problems(rep)[0])

    def test_honest_rename_still_passes(self):
        self.r.write("data/MANIFEST.md", manifest(("day1.zst", SHA_A)))
        self.r.commit("manifest")
        self.results("results/run.json", [{"file": "day1.zst", "sha256": SHA_A}])
        self.r.commit("results")
        self.r.git("mv", "01-demo/results/run.json", "01-demo/results/run2.json")
        self.r.commit("rename")
        rep = self.check()
        self.assertEqual(rep.failures, 0, self.problems(rep))

    def test_strict_json_outside_a_results_folder_is_read(self):
        self.r.write("claimcheck_provenance.txt", "solver/out/*\n")
        self.r.write("solver/out/run.json", json.dumps({"mean": 1.5}))
        self.r.commit("out")
        rep = self.check()
        self.assertEqual(rep.required, ["solver/out/run.json"])


class TestEveryVersion(unittest.TestCase):
    """Each version of a results file is checked, not only the first."""

    def setUp(self):
        self.r = Repo()
        self.r.write(".gitignore", GITIGNORE)
        self.r.write("code.py", "print(1)\n")
        self.r.write("data/MANIFEST.md", manifest(("day1.zst", SHA_A)))
        self.r.commit("code and manifest")

    def tearDown(self):
        self.r.close()

    def head(self):
        return subprocess.run(["git", "-C", str(self.r.top), "rev-parse", "HEAD"], capture_output=True,
                              text=True, check=True).stdout.strip()

    def write(self, rel, mean, inputs=None, code=None, outputs=None, stamp=True):
        data = {"mean": mean}
        if stamp:
            data["provenance"] = {"code_commit": code or self.head()[:7],
                                  "inputs": inputs if inputs is not None else [{"file": "day1.zst", "sha256": SHA_A}]}
            if outputs:
                data["provenance"]["outputs"] = outputs
        self.r.write(rel, json.dumps(data))
        return data.get("provenance")

    def check(self):
        return check_provenance(self.r.root)

    def problems(self, rep):
        return [p for s in rep.stamped + rep.binaries for p in s.problems] + rep.required

    def test_values_edited_with_stamp_left_fails(self):
        self.write("results/run.json", 1.5)
        self.r.commit("results")
        self.r.replace("results/run.json", "1.5", "2.5")
        self.r.commit("edit")
        rep = self.check()
        self.assertEqual(rep.failures, 1, self.problems(rep))
        self.assertIn("stamp left as it was", self.problems(rep)[0])

    def test_uncommitted_edit_with_stamp_left_fails(self):
        self.write("results/run.json", 1.5)
        self.r.commit("results")
        self.r.replace("results/run.json", "1.5", "2.5")
        rep = self.check()
        self.assertEqual(rep.failures, 1, self.problems(rep))
        self.assertIn("stamp left as it was", self.problems(rep)[0])

    def test_edit_hidden_behind_an_unstamped_version_fails(self):
        stamp = self.write("results/run.json", 1.5)
        self.r.commit("results")
        self.write("results/run.json", 2.5, stamp=False)
        self.r.commit("no stamp")
        self.r.write("results/run.json", json.dumps({"mean": 2.5, "provenance": stamp}))
        self.r.commit("stamp back")
        rep = self.check()
        self.assertEqual(rep.failures, 1, self.problems(rep))
        self.assertIn("stamp left as it was", self.problems(rep)[0])

    def test_edit_through_a_rename_fails(self):
        self.write("results/run.json", 1.5)
        self.r.commit("results")
        self.r.git("mv", "01-demo/results/run.json", "01-demo/results/run2.json")
        self.r.commit("rename")
        self.r.replace("results/run2.json", "1.5", "2.5")
        self.r.commit("edit")
        rep = self.check()
        self.assertEqual(rep.failures, 1, self.problems(rep))
        self.assertIn("stamp left as it was", self.problems(rep)[0])

    def test_reformat_without_new_values_passes(self):
        stamp = self.write("results/run.json", 1.5)
        self.r.commit("results")
        self.r.write("results/run.json", json.dumps({"mean": 1.5, "provenance": stamp}, indent=2))
        self.r.commit("indent")
        rep = self.check()
        self.assertEqual(rep.failures, 0, self.problems(rep))

    def test_regenerate_with_a_new_stamp_passes(self):
        self.write("results/run.json", 1.5)
        self.r.commit("results")
        self.r.append("data/MANIFEST.md", f"| day2.zst | {SHA_B} |\n")
        self.r.commit("new day")
        self.write("results/run.json", 2.5, inputs=[{"file": "day2.zst", "sha256": SHA_B}])
        self.r.commit("rerun")
        rep = self.check()
        self.assertEqual(rep.failures, 0, self.problems(rep))
        self.assertEqual(rep.stamped[0].versions, 2)

    def test_new_stamp_with_row_in_the_same_commit_fails(self):
        self.write("results/run.json", 1.5)
        self.r.commit("results")
        self.r.append("data/MANIFEST.md", f"| day2.zst | {SHA_B} |\n")
        self.write("results/run.json", 2.5, inputs=[{"file": "day2.zst", "sha256": SHA_B}])
        self.r.commit("rerun and row together")
        rep = self.check()
        self.assertEqual(rep.failures, 1, self.problems(rep))
        self.assertIn("in the same commit as the results", self.problems(rep)[0])

    def test_bad_first_stamp_stays_a_failure(self):
        self.write("results/run.json", 1.5, inputs=[{"file": "day2.zst", "sha256": SHA_B}])
        self.r.commit("results")
        self.write("results/run.json", 2.5)
        self.r.commit("rerun")
        rep = self.check()
        self.assertEqual(rep.failures, 1, self.problems(rep))
        self.assertIn("is not in data/MANIFEST.md", self.problems(rep)[0])

    def test_strict_version_without_a_stamp_fails(self):
        self.r.write("claimcheck_provenance.txt", "results/*\n")
        self.write("results/run.json", 1.5, stamp=False)
        self.r.commit("results, no stamp")
        self.write("results/run.json", 2.5)
        self.r.commit("stamped")
        rep = self.check()
        self.assertEqual(rep.failures, 1, self.problems(rep))
        self.assertIn("no stamp", self.problems(rep)[0])

    def binary(self, data=b"\x00table v1"):
        p = self.r.root / "results/table/t.npz"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
        import hashlib
        return hashlib.sha256(data).hexdigest()

    def test_strict_binary_unchanged_passes(self):
        self.r.write("claimcheck_provenance.txt", "results/*\n")
        self.binary()
        self.write("results/table/t.json", 1.5)
        self.r.commit("table")
        rep = self.check()
        self.assertEqual(rep.failures, 0, self.problems(rep))
        self.assertEqual([b.path for b in rep.binaries], ["results/table/t.npz"])

    def test_strict_binary_changed_alone_fails(self):
        self.r.write("claimcheck_provenance.txt", "results/*\n")
        self.binary()
        self.write("results/table/t.json", 1.5)
        self.r.commit("table")
        self.binary(b"\x00table v2")
        self.r.commit("new bytes")
        rep = self.check()
        self.assertEqual(rep.failures, 1, self.problems(rep))
        self.assertEqual(rep.binaries[0].path, "results/table/t.npz")
        self.assertIn("lists its sha256", self.problems(rep)[0])

    def test_strict_binary_with_real_bytes_changed_alone_fails_cleanly(self):
        self.r.write("claimcheck_provenance.txt", "results/*\n")
        self.binary(bytes(range(256)))
        self.write("results/table/t.json", 1.5)
        self.r.commit("table")
        self.binary(b"\xf5\xff" + bytes(range(255, -1, -1)))
        self.r.commit("new bytes")
        rep = self.check()
        self.assertEqual(rep.failures, 1, self.problems(rep))
        self.assertIn("lists its sha256", self.problems(rep)[0])

    def test_strict_binary_changed_uncommitted_fails(self):
        self.r.write("claimcheck_provenance.txt", "results/*\n")
        self.binary()
        self.write("results/table/t.json", 1.5)
        self.r.commit("table")
        self.binary(b"\x00table v2")
        rep = self.check()
        self.assertEqual(rep.failures, 1, self.problems(rep))

    def test_strict_binary_changed_with_wrong_recorded_hash_fails(self):
        self.r.write("claimcheck_provenance.txt", "results/*\n")
        self.binary()
        self.write("results/table/t.json", 1.5)
        self.r.commit("table")
        self.binary(b"\x00table v2")
        self.write("results/table/t.json", 2.5, outputs=[{"file": "t.npz", "sha256": SHA_B}])
        self.r.commit("rebuilt")
        rep = self.check()
        self.assertEqual(rep.failures, 1, self.problems(rep))

    def test_strict_binary_rebuilt_with_its_hash_in_a_sibling_stamp_passes(self):
        self.r.write("claimcheck_provenance.txt", "results/*\n")
        self.binary()
        self.write("results/table/t.json", 1.5)
        self.r.commit("table")
        sha = self.binary(b"\x00table v2")
        self.write("results/table/t.json", 2.5, outputs=[{"file": "t.npz", "sha256": sha}])
        self.r.commit("rebuilt")
        rep = self.check()
        self.assertEqual(rep.failures, 0, self.problems(rep))


class TestManifestRows(unittest.TestCase):
    """The row holding a hash has to name the file and stand as a live row."""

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

    def results(self, inputs):
        self.r.write("results/run.json", json.dumps({"mean": 1.5, "provenance": {"code_commit": self.head()[:7],
                                                                                  "inputs": inputs}}))
        self.r.commit("results")

    def problems(self):
        rep = check_provenance(self.r.root)
        return [p for s in rep.stamped for p in s.problems]

    def test_row_naming_another_file_fails(self):
        self.r.write("data/MANIFEST.md", manifest(("other.zst", SHA_A)))
        self.r.commit("manifest")
        self.results([{"file": "day1.zst", "sha256": SHA_A}])
        probs = self.problems()
        self.assertEqual(len(probs), 1, probs)
        self.assertIn("names another file", probs[0])

    def test_row_under_a_rejected_heading_fails(self):
        self.r.write("data/MANIFEST.md", manifest(("day2.zst", SHA_B)) +
                     "\n## Rejected copies\n\n| File | SHA256 |\n|---|---|\n" + f"| day1.zst | {SHA_A} |\n")
        self.r.commit("manifest")
        self.results([{"file": "day1.zst", "sha256": SHA_A}])
        probs = self.problems()
        self.assertEqual(len(probs), 1, probs)
        self.assertIn("rejected or superseded", probs[0])

    def test_row_marked_superseded_fails(self):
        self.r.write("data/MANIFEST.md", "| File | SHA256 | Note |\n|---|---|---|\n" +
                     f"| day1.zst | {SHA_A} | superseded by the second copy |\n")
        self.r.commit("manifest")
        self.results([{"file": "day1.zst", "sha256": SHA_A}])
        probs = self.problems()
        self.assertEqual(len(probs), 1, probs)
        self.assertIn("rejected or superseded", probs[0])

    def test_struck_row_fails(self):
        self.r.write("data/MANIFEST.md", "| File | SHA256 |\n|---|---|\n" + f"| ~~day1.zst~~ | ~~{SHA_A}~~ |\n")
        self.r.commit("manifest")
        self.results([{"file": "day1.zst", "sha256": SHA_A}])
        probs = self.problems()
        self.assertEqual(len(probs), 1, probs)

    def test_rejected_heading_renamed_after_results_fails(self):
        self.r.write("data/MANIFEST.md", "# Data\n\n## Rejected\n\n| File | SHA256 |\n|---|---|\n" +
                     f"| day1.zst | {SHA_A} |\n")
        self.r.commit("manifest")
        self.results([{"file": "day1.zst", "sha256": SHA_A}])
        self.r.replace("data/MANIFEST.md", "## Rejected", "## Files")
        self.r.commit("heading renamed")
        probs = self.problems()
        self.assertEqual(len(probs), 1, probs)
        self.assertIn("came after the results", probs[0])

    def test_row_renamed_to_the_file_after_results_fails(self):
        self.r.write("data/MANIFEST.md", manifest(("other.zst", SHA_A)))
        self.r.commit("manifest")
        self.results([{"file": "day1.zst", "sha256": SHA_A}])
        self.r.replace("data/MANIFEST.md", "other.zst", "day1.zst")
        self.r.commit("row now names day1")
        probs = self.problems()
        self.assertEqual(len(probs), 1, probs)
        self.assertIn("came after the results", probs[0])

    def test_input_with_no_file_name_fails(self):
        self.r.write("data/MANIFEST.md", manifest(("day1.zst", SHA_A)))
        self.r.commit("manifest")
        self.results([{"sha256": SHA_A}])
        probs = self.problems()
        self.assertEqual(len(probs), 1, probs)
        self.assertIn("no file name", probs[0])

    def test_path_in_stamp_matches_the_basename_in_the_row(self):
        self.r.write("data/MANIFEST.md", "| File | MD5 | Size |\n|---|---|---|\n" +
                     f"| binance_swap-BTCUSDT-2026-12-09.txt.zst | {MD5_C} | 10 |\n")
        self.r.commit("manifest")
        self.results([{"file": "data/binance_swap-BTCUSDT-2026-12-09.txt.zst", "md5": MD5_C}])
        self.assertEqual(self.problems(), [])

    def test_name_inside_a_longer_name_does_not_count(self):
        self.r.write("data/MANIFEST.md", manifest(("xday1.zst.bak", SHA_A)))
        self.r.commit("manifest")
        self.results([{"file": "day1.zst", "sha256": SHA_A}])
        self.assertEqual(len(self.problems()), 1)

class TestProvenanceReport(unittest.TestCase):
    def setUp(self):
        self.r = Repo()
        self.r.write(".gitignore", GITIGNORE)
        self.r.write("data/MANIFEST.md", manifest(("day1.zst", SHA_A)))
        self.r.commit("manifest")
        self.code = subprocess.run(["git", "-C", str(self.r.top), "rev-parse", "--short=7", "HEAD"],
                                   capture_output=True, text=True, check=True).stdout.strip()

    def tearDown(self):
        self.r.close()

    def stamp(self, digest):
        return json.dumps({"provenance": {"code_commit": self.code,
                                          "inputs": [{"file": "day1.zst", "sha256": digest}]}})

    def test_pass_exits_zero(self):
        self.r.write("results/run.json", self.stamp(SHA_A))
        self.r.commit("results")
        code, out = self.r.run()
        self.assertEqual(code, EXIT_PASS, out)
        self.assertIn("PASS  results/run.json", out)

    def test_missing_hash_exits_one(self):
        self.r.write("results/run.json", self.stamp(SHA_B))
        self.r.commit("results")
        code, out = self.r.run()
        self.assertEqual(code, EXIT_FAIL, out)
        self.assertIn("FAIL  results/run.json", out)

    def test_only_unstamped_results_is_nothing_checked(self):
        self.r.write("results/run.json", json.dumps({"mean": 1}))
        self.r.commit("results")
        code, out = self.r.run()
        self.assertEqual(code, EXIT_NOTHING_CHECKED, out)
        self.assertIn("none of 1 results files carry a stamp", out)

    def test_no_provenance_flag_skips(self):
        self.r.write("results/run.json", self.stamp(SHA_B))
        self.r.commit("results")
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = main([str(self.r.root), "--no-provenance", "--no-sources", "--no-untagged"])
        self.assertEqual(code, EXIT_NOTHING_CHECKED, buf.getvalue())
        self.assertNotIn("Provenance", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
