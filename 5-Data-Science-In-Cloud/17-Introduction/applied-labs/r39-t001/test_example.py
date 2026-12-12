"""Unit tests for the Lesson 17 security-scenario rubric example."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

import example  # noqa: E402


class SecurityScenarioRubricTests(unittest.TestCase):
    """Verify normal, boundary, and failure rubric behaviors."""

    def test_default_three_scenarios_pass(self) -> None:
        scenarios = example.build_default_scenarios()
        self.assertEqual(len(scenarios), 3)

        summary = example.evaluate_scenarios(scenarios)
        self.assertTrue(summary["all_passed"])
        self.assertEqual(summary["counts"], {"PASS": 3, "FAIL": 0, "NEEDS_REVIEW": 0})
        for result in summary["results"]:
            self.assertEqual(result["status"], "PASS")
            self.assertIn("human review", result["human_review_note"].lower())

    def test_missing_asset_fails(self) -> None:
        scenario = {
            "scenario_id": "missing-asset",
            "lesson_section": "Real-time social media sentiment analysis",
            "threat": "Unauthorized access via leaked API token",
            "control": "Store API keys in a managed vault with RBAC",
            "residual_risk": "Low: token rotation delay",
        }
        result = example.evaluate_scenario(scenario)
        self.assertEqual(result.status, "FAIL")
        self.assertIn("asset", result.missing_fields)

    def test_blank_asset_fails(self) -> None:
        scenario = {
            "scenario_id": "blank-asset",
            "lesson_section": "Scientific papers analysis",
            "asset": "   ",
            "threat": "Data leakage of sensitive extracts",
            "control": "Encrypt data with TLS and restrict access with RBAC",
            "residual_risk": "Low",
        }
        result = example.evaluate_scenario(scenario)
        self.assertEqual(result.status, "FAIL")
        self.assertIn("asset", result.missing_fields)

    def test_unrelated_control_is_flagged_for_review(self) -> None:
        scenario = {
            "scenario_id": "unrelated-control",
            "lesson_section": "Real-time social media sentiment analysis",
            "asset": "Event Hub ingestion stream",
            "threat": "Unauthorized access via leaked Twitter API token",
            "control": "Change dashboard chart colors to improve readability",
            "residual_risk": "High: control does not mitigate leaked credentials",
        }
        result = example.evaluate_scenario(scenario)
        self.assertEqual(result.status, "NEEDS_REVIEW")
        self.assertEqual(result.missing_fields, [])
        self.assertEqual(result.matched_control_keywords, [])

    def test_unrecognized_threat_is_flagged_for_review(self) -> None:
        scenario = {
            "scenario_id": "unknown-threat",
            "lesson_section": "Scientific papers analysis",
            "asset": "Power BI dashboard",
            "threat": "Unexpected font rendering quirk in browser",
            "control": "Use standard web-safe fonts",
            "residual_risk": "Negligible",
        }
        result = example.evaluate_scenario(scenario)
        self.assertEqual(result.status, "NEEDS_REVIEW")

    def test_cli_runs_in_fresh_process_and_strict_exits_nonzero_on_failure(self) -> None:
        script_path = MODULE_DIR / "example.py"
        ok_proc = subprocess.run(
            [sys.executable, str(script_path)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(ok_proc.returncode, 0, msg=ok_proc.stderr)
        payload = json.loads(ok_proc.stdout)
        self.assertEqual(payload["total"], 3)
        self.assertEqual(payload["counts"]["PASS"], 3)

        bad_scenarios = [
            {
                "scenario_id": "bad-cli-case",
                "lesson_section": "Real-time social media sentiment analysis",
                "threat": "Unauthorized access via leaked token",
                "control": "Use RBAC and key vault",
                "residual_risk": "Low",
            }
        ]
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as handle:
            json.dump(bad_scenarios, handle)
            temp_path = Path(handle.name)
        try:
            fail_proc = subprocess.run(
                [sys.executable, str(script_path), "--input", str(temp_path), "--strict"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(fail_proc.returncode, 0)
            fail_payload = json.loads(fail_proc.stdout)
            self.assertEqual(fail_payload["counts"]["FAIL"], 1)
        finally:
            temp_path.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
