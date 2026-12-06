"""Unit tests for R39-T005: security-scenario rubric — offline service adapter."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

import example  # noqa: E402


class SecurityScenarioRubricTests(unittest.TestCase):
    """Verify normal, boundary, failure, and adapter-interface behaviors."""

    def test_default_scenarios_summary(self) -> None:
        report = example.evaluate_scenarios()
        self.assertEqual(report["task"], "R39-T005")
        self.assertEqual(report["lesson"], "1-Introduction/03-defining-data")
        self.assertTrue(report["simulation"])
        self.assertEqual(report["total"], 3)
        self.assertEqual(report["pass_count"], 1)
        self.assertEqual(report["fail_count"], 1)
        self.assertEqual(report["review_count"], 1)
        self.assertGreaterEqual(len(report["unverified_real_service_behaviors"]), 3)

    def test_complete_scenario_passes(self) -> None:
        scenarios = {s.scenario_id: s for s in example.build_default_scenarios()}
        result = example.evaluate_scenario(scenarios["S1-structured-customer-db-pass"])
        self.assertEqual(result["verdict"], "PASS")
        self.assertEqual(result["missing_fields"], [])
        self.assertTrue(result["human_review_required"])
        self.assertTrue(result["alignment"]["aligned"])
        self.assertEqual(result["alignment"]["adapter"], "deterministic_local_adapter")

    def test_missing_asset_fails_and_whitespace_boundary(self) -> None:
        scenarios = {s.scenario_id: s for s in example.build_default_scenarios()}
        result = example.evaluate_scenario(scenarios["S2-missing-asset-fail"])
        self.assertEqual(result["verdict"], "FAIL")
        self.assertEqual(result["missing_fields"], ["asset"])
        self.assertIsNone(result["alignment"])

        whitespace_asset = {
            "scenario_id": "S2-boundary-whitespace",
            "asset": "   \t\n  ",
            "threat": "Tampered sensor log",
            "control": "Verify cryptographic checksums",
            "residual-risk": "Hardware fault before signing",
        }
        boundary_result = example.evaluate_scenario(whitespace_asset)
        self.assertEqual(boundary_result["verdict"], "FAIL")
        self.assertEqual(boundary_result["missing_fields"], ["asset"])

    def test_unrelated_control_flagged_for_review(self) -> None:
        scenarios = {s.scenario_id: s for s in example.build_default_scenarios()}
        result = example.evaluate_scenario(scenarios["S3-unrelated-control-review"])
        self.assertEqual(result["verdict"], "REVIEW")
        self.assertEqual(result["missing_fields"], [])
        self.assertFalse(result["alignment"]["aligned"])
        self.assertTrue(result["human_review_required"])

    def test_callable_interface_supports_custom_adapter(self) -> None:
        scenarios = {s.scenario_id: s for s in example.build_default_scenarios()}
        calls: list[tuple[str, str]] = []

        def custom_stub_adapter(threat: str, control: str) -> dict[str, object]:
            calls.append((threat, control))
            return {
                "aligned": False,
                "reason": "Stubbed override for interface test",
                "simulation": True,
            }

        result = example.evaluate_scenario(
            scenarios["S1-structured-customer-db-pass"],
            evaluator=custom_stub_adapter,
        )
        self.assertEqual(len(calls), 1)
        self.assertEqual(result["verdict"], "REVIEW")

    def test_malformed_adapter_output_raises(self) -> None:
        scenarios = {s.scenario_id: s for s in example.build_default_scenarios()}

        def broken_adapter(_threat: str, _control: str) -> dict[str, object]:
            return {"reason": "missing aligned key"}

        with self.assertRaises(ValueError):
            example.evaluate_scenario(
                scenarios["S1-structured-customer-db-pass"],
                evaluator=broken_adapter,
            )

    def test_cli_outputs_valid_json_in_fresh_process(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(MODULE_DIR / "example.py")],
            capture_output=True,
            text=True,
            check=True,
        )
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["total"], 3)
        self.assertEqual(payload["pass_count"], 1)
        self.assertEqual(payload["fail_count"], 1)
        self.assertEqual(payload["review_count"], 1)


if __name__ == "__main__":
    unittest.main()
