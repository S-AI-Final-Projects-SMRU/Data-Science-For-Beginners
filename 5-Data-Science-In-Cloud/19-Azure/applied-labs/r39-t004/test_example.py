"""Unit tests for the r39-t004 security-scenario rubric and state-trace invariant."""

from __future__ import annotations

import copy
import io
from contextlib import redirect_stdout
import json
from pathlib import Path
import sys
import unittest

LAB_DIR = Path(__file__).resolve().parent
if str(LAB_DIR) not in sys.path:
    sys.path.insert(0, str(LAB_DIR))

import example  # noqa: E402


class SecurityScenarioRubricTests(unittest.TestCase):
    """Verify normal, boundary, failure, and state-trace invariant behaviors."""

    def setUp(self) -> None:
        self.scenarios = {s.scenario_id: s for s in example.build_default_scenarios()}

    def test_complete_scenario_passes_with_valid_trace(self) -> None:
        result = example.evaluate_scenario(self.scenarios["S1-workspace-rbac-pass"])
        self.assertEqual(result["verdict"], "PASS")
        self.assertFalse(result["review_required"])
        self.assertTrue(result["simulation"])
        self.assertEqual(len(result["trace"]), 4)
        self.assertEqual(
            [step["step"] for step in result["trace"]],
            list(example.EXPECTED_STEPS),
        )
        self.assertTrue(result["trace"][1]["has_asset"])
        self.assertTrue(result["trace"][1]["is_complete"])
        self.assertTrue(result["trace"][2]["control_aligned"])
        example.verify_state_trace_invariant(result)

    def test_missing_asset_scenario_fails(self) -> None:
        result = example.evaluate_scenario(self.scenarios["S2-missing-asset-fail"])
        self.assertEqual(result["verdict"], "FAIL")
        self.assertFalse(result["review_required"])
        self.assertFalse(result["trace"][1]["has_asset"])
        self.assertFalse(result["trace"][1]["is_complete"])
        self.assertIn("asset", result["trace"][1]["missing_fields"])
        example.verify_state_trace_invariant(result)

    def test_unrelated_control_is_flagged_for_review(self) -> None:
        result = example.evaluate_scenario(
            self.scenarios["S3-unrelated-control-review"]
        )
        self.assertEqual(result["verdict"], "REVIEW")
        self.assertTrue(result["review_required"])
        self.assertTrue(result["trace"][1]["is_complete"])
        self.assertFalse(result["trace"][2]["control_aligned"])
        example.verify_state_trace_invariant(result)

    def test_evaluate_all_summary_counts(self) -> None:
        report = example.evaluate_all()
        self.assertEqual(report["total"], 3)
        self.assertEqual(report["pass_count"], 1)
        self.assertEqual(report["fail_count"], 1)
        self.assertEqual(report["review_count"], 1)

    def test_deliberate_wrong_result_violates_invariant(self) -> None:
        result = example.evaluate_scenario(self.scenarios["S2-missing-asset-fail"])
        corrupted = copy.deepcopy(result)
        corrupted["verdict"] = "PASS"
        with self.assertRaises(ValueError):
            example.verify_state_trace_invariant(corrupted)

        review_result = example.evaluate_scenario(
            self.scenarios["S3-unrelated-control-review"]
        )
        corrupted_trace = copy.deepcopy(review_result)
        corrupted_trace["trace"][2]["control_aligned"] = True
        with self.assertRaises(ValueError):
            example.verify_state_trace_invariant(corrupted_trace)

    def test_cli_main_outputs_valid_json(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            exit_code = example.main([])
        self.assertEqual(exit_code, 0)
        payload = json.loads(buf.getvalue())
        self.assertEqual(payload["total"], 3)


if __name__ == "__main__":
    unittest.main()
