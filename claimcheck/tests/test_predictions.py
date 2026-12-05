"""Tests for the predictions order check. Run from the repo root with `python -m unittest discover claimcheck/tests`."""

import unittest

from claimcheck.__main__ import EXIT_FAIL, EXIT_PASS
from claimcheck.predictions import check_predictions
from claimcheck.tests.test_prereg import Repo

PRED = "# Predictions\n\nP1: the ratio goes to zero.\n\n## Deviations\n"


class TestPredictionsOrder(unittest.TestCase):
    def setUp(self):
        self.r = Repo()
        self.r.write("README.md", "demo\n")

    def tearDown(self):
        self.r.close()

    def test_predictions_first_then_results_passes(self):
        self.r.write("model-check/PREDICTIONS.md", PRED)
        self.r.commit("predictions")
        self.r.write("model-check/results/run.json", "{}")
        self.r.commit("results")
        code, out = self.r.run()
        self.assertEqual(code, EXIT_PASS, out)
        self.assertIn("after the predictions", out)

    def test_results_in_same_commit_fail(self):
        self.r.write("model-check/PREDICTIONS.md", PRED)
        self.r.write("model-check/results/run.json", "{}")
        self.r.commit("both")
        code, out = self.r.run()
        self.assertEqual(code, EXIT_FAIL, out)
        self.assertIn("in the same commit as the predictions", out)

    def test_results_before_predictions_fail(self):
        self.r.write("model-check/results/run.json", "{}")
        self.r.commit("results")
        self.r.write("model-check/PREDICTIONS.md", PRED)
        self.r.commit("predictions")
        code, out = self.r.run()
        self.assertEqual(code, EXIT_FAIL, out)
        self.assertIn("before the predictions", out)

    def test_uncommitted_predictions_with_results_fail(self):
        self.r.write("model-check/PREDICTIONS.md", PRED)
        self.r.write("model-check/results/run.json", "{}")
        code, out = self.r.run()
        self.assertEqual(code, EXIT_FAIL, out)

    def test_uncommitted_results_after_committed_predictions_pass(self):
        self.r.write("model-check/PREDICTIONS.md", PRED)
        self.r.commit("predictions")
        self.r.write("model-check/results/run.json", "{}")
        code, out = self.r.run()
        self.assertEqual(code, EXIT_PASS, out)

    def test_results_elsewhere_are_not_counted(self):
        self.r.write("results/step0.json", "{}")
        self.r.commit("other results")
        self.r.write("model-check/PREDICTIONS.md", PRED)
        self.r.commit("predictions")
        reps = check_predictions(self.r.root)
        self.assertEqual([t.path for t in reps[0].results], [])

    def test_edit_after_results_outside_deviations_fails(self):
        self.r.write("model-check/PREDICTIONS.md", PRED)
        self.r.commit("predictions")
        self.r.write("model-check/results/run.json", "{}")
        self.r.commit("results")
        self.r.replace("model-check/PREDICTIONS.md", "goes to zero", "stays small")
        self.r.commit("edit")
        code, out = self.r.run()
        self.assertEqual(code, EXIT_FAIL, out)
        self.assertIn("outside Deviations", out)

    def test_note_under_deviations_passes(self):
        self.r.write("model-check/PREDICTIONS.md", PRED)
        self.r.commit("predictions")
        self.r.write("model-check/results/run.json", "{}")
        self.r.commit("results")
        self.r.append("model-check/PREDICTIONS.md", "A later change, explained.\n")
        self.r.commit("deviation")
        code, out = self.r.run()
        self.assertEqual(code, EXIT_PASS, out)


if __name__ == "__main__":
    unittest.main()
