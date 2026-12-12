"""Unit tests for R39-T010 security-scenario rubric checker."""

from __future__ import annotations

import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

LAB_DIR = Path(__file__).resolve().parent
if str(LAB_DIR) not in sys.path:
    sys.path.insert(0, str(LAB_DIR))

import example  # noqa: E402


class TestSecurityScenarioRubric(unittest.TestCase):
    """Verify structural rubric verdicts, applied questions, and failure modes."""

    def test_complete_scenario_passes(self) -> None:
        result = example.evaluate_scenario(example.SCENARIOS[0])
        self.assertEqual(result["id"], "S1-banking-fraud-pass")
        self.assertEqual(result["verdict"], "PASS")
        self.assertEqual(result["reason"], "complete_and_consistent")
        self.assertIn("human review", result["human_review_note"].lower())

    def test_missing_asset_fails(self) -> None:
        result = example.evaluate_scenario(example.SCENARIOS[1])
        self.assertEqual(result["id"], "S2-research-bias-missing-asset-fail")
        self.assertEqual(result["verdict"], "FAIL")
        self.assertEqual(result["reason"], "missing_asset")
        self.assertEqual(result["missing_fields"], ["asset"])

    def test_unrelated_control_flagged_for_review(self) -> None:
        result = example.evaluate_scenario(example.SCENARIOS[2])
        self.assertEqual(result["id"], "S3-planetary-unrelated-control-review")
        self.assertEqual(result["verdict"], "REVIEW")
        self.assertEqual(result["reason"], "control_unrelated_to_threat")

    def test_applied_question_checks_pass(self) -> None:
        q1 = example.check_applied_question_1()
        q2 = example.check_applied_question_2()
        q3 = example.check_applied_question_3()
        self.assertTrue(q1["passed"])
        self.assertTrue(q2["passed"])
        self.assertTrue(q3["passed"])

    def test_deliberate_wrong_scenario_fails_applied_check(self) -> None:
        mutated = copy.deepcopy(example.SCENARIOS)
        mutated[0]["control"] = "Change dashboard font color to blue"
        q1 = example.check_applied_question_1(mutated)
        self.assertFalse(q1["passed"])
        self.assertEqual(q1["actual"]["verdict"], "REVIEW")

    def test_missing_non_asset_field_fails(self) -> None:
        mutated = copy.deepcopy(example.SCENARIOS[0])
        mutated["residual_risk"] = "   "
        result = example.evaluate_scenario(mutated)
        self.assertEqual(result["verdict"], "FAIL")
        self.assertEqual(result["reason"], "missing_required_field")
        self.assertEqual(result["missing_fields"], ["residual_risk"])

    def test_fresh_process_cli_output(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertTrue(payload["simulation"])
        self.assertEqual(payload["total"], 3)
        self.assertEqual(payload["pass_count"], 1)
        self.assertEqual(payload["fail_count"], 1)
        self.assertEqual(payload["review_count"], 1)
        self.assertEqual(len(payload["applied_question_checks"]), 3)
        self.assertTrue(all(item["passed"] for item in payload["applied_question_checks"]))


if __name__ == "__main__":
    unittest.main()
