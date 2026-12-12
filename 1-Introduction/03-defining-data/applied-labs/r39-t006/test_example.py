"""Unit tests for the R39-T006 Defining Data security-scenario rubric example."""

from __future__ import annotations

import contextlib
import io
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

MODULE_DIR = Path(__file__).resolve().parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

import example  # noqa: E402


class SecurityScenarioRubricTests(unittest.TestCase):
    """Verify normal, boundary, failure, and before/after equivalence behavior."""

    def test_complete_scenario_passes(self) -> None:
        result = example.evaluate_scenario(example.DEFAULT_SCENARIOS[0])
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["missing_fields"], [])
        self.assertTrue(result["alignment_matched_domains"])
        self.assertTrue(result["requires_human_review"])

    def test_missing_asset_fails(self) -> None:
        result = example.evaluate_scenario(example.DEFAULT_SCENARIOS[1])
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["missing_fields"], ["asset"])
        self.assertEqual(result["alignment_matched_domains"], [])

    def test_unrelated_control_flagged_for_review(self) -> None:
        result = example.evaluate_scenario(example.DEFAULT_SCENARIOS[2])
        self.assertEqual(result["status"], "REVIEW")
        self.assertEqual(result["missing_fields"], [])
        self.assertEqual(result["alignment_matched_domains"], [])
        self.assertTrue(result["requires_human_review"])

    def test_whitespace_and_missing_residual_risk_boundary(self) -> None:
        boundary_scenario = {
            "id": "boundary-missing-fields",
            "asset": "   ",
            "threat": "Database query tampering",
            "control": "Role-based access control",
        }
        result = example.evaluate_scenario(boundary_scenario)
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["missing_fields"], ["asset", "residual-risk"])

    def test_extracted_responsibility_alignment_checker(self) -> None:
        aligned = example.assess_threat_control_alignment(
            "API credential leakage in JSON feed",
            "TLS encryption and API key rotation",
        )
        self.assertTrue(aligned["aligned"])
        self.assertIn("api_and_transport", aligned["matched_domains"])

        unrelated = example.assess_threat_control_alignment(
            "API credential leakage in JSON feed",
            "Office printer paper shredding",
        )
        self.assertFalse(unrelated["aligned"])
        self.assertEqual(unrelated["matched_domains"], [])

    def test_before_after_equivalence_on_fixture(self) -> None:
        verification = example.verify_before_after_equivalence(example.DEFAULT_SCENARIOS)
        self.assertTrue(verification["equivalent"])
        self.assertEqual(verification["baseline"], verification["refactored"])
        self.assertEqual(
            verification["extracted_responsibility"],
            "assess_threat_control_alignment",
        )

    def test_deliberate_wrong_result_breaks_equivalence(self) -> None:
        with mock.patch.object(
            example,
            "assess_threat_control_alignment",
            return_value={"aligned": False, "matched_domains": []},
        ):
            verification = example.verify_before_after_equivalence(
                example.DEFAULT_SCENARIOS
            )
        self.assertFalse(verification["equivalent"])
        self.assertNotEqual(verification["baseline"], verification["refactored"])

    def test_cli_main_outputs_expected_summary(self) -> None:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            exit_code = example.main()
        self.assertEqual(exit_code, 0)
        payload = json.loads(buf.getvalue())
        self.assertEqual(payload["task"], "R39-T006")
        self.assertTrue(payload["simulation"])
        self.assertEqual(payload["total"], 3)
        self.assertEqual(payload["pass_count"], 1)
        self.assertEqual(payload["fail_count"], 1)
        self.assertEqual(payload["review_count"], 1)
        self.assertTrue(payload["before_after_equivalent"])


if __name__ == "__main__":
    unittest.main()
