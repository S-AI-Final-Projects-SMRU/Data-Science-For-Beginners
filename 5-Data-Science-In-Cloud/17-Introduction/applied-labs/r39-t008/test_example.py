"""Unit tests for R39-T008 security-scenario rubric and failure/recovery demo."""

from __future__ import annotations

import io
import json
import unittest
from contextlib import redirect_stdout
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from example import (  # noqa: E402
    default_scenarios,
    evaluate_scenario,
    main,
    run_failure_and_recovery_demo,
)


class SecurityScenarioRubricTests(unittest.TestCase):
    def test_complete_scenario_passes(self) -> None:
        scenarios = default_scenarios()
        result = evaluate_scenario(scenarios[0])
        self.assertEqual(result.status, "PASS")
        self.assertTrue(result.passed)
        self.assertTrue(result.needs_human_review)
        self.assertEqual(result.errors, [])

    def test_missing_asset_fails_with_explanation(self) -> None:
        scenarios = default_scenarios()
        result = evaluate_scenario(scenarios[1])
        self.assertEqual(result.status, "FAIL")
        self.assertFalse(result.passed)
        self.assertTrue(any("asset" in err for err in result.errors))
        self.assertIn("failed structural validation", result.explanation)

    def test_unrelated_control_is_flagged_for_review(self) -> None:
        scenarios = default_scenarios()
        result = evaluate_scenario(scenarios[2])
        self.assertEqual(result.status, "FLAG_FOR_REVIEW")
        self.assertFalse(result.passed)
        self.assertTrue(result.needs_human_review)
        self.assertTrue(any("not mapped to threat" in w for w in result.warnings))

    def test_failure_and_recovery_sequence(self) -> None:
        report = run_failure_and_recovery_demo()
        recovery = report["failure_and_recovery"]
        self.assertFalse(recovery["invalid_input_result"]["passed"])
        self.assertEqual(recovery["invalid_input_result"]["status"], "FAIL")
        self.assertTrue(recovery["recovered_input_result"]["passed"])
        self.assertEqual(recovery["recovered_input_result"]["status"], "PASS")
        self.assertTrue(recovery["recovered"])

    def test_recovered_scenario_residual_risk_is_updated(self) -> None:
        scenarios = default_scenarios()
        recovered = {
            **scenarios[1],
            "scenario_id": "scenario-2-scientific-papers-recovered",
            "asset": "Simulated Cosmos DB and Text Analytics paper store",
            "residual_risk": (
                "Low (simulated): Cosmos DB and Text Analytics paper store is now "
                "explicitly named and covered by least-privilege RBAC and TLS; human "
                "review verifies IAM role assignments."
            ),
        }
        self.assertNotIn("missing asset", recovered["residual_risk"].lower())
        self.assertEqual(evaluate_scenario(recovered).status, "PASS")

    def test_boundary_blank_whitespace_fields_fail(self) -> None:
        blank_scenario = {
            "scenario_id": "boundary-whitespace",
            "asset": "   ",
            "threat": "unauthenticated_stream_injection",
            "control": "token_auth_and_schema_validation",
            "residual_risk": "",
        }
        result = evaluate_scenario(blank_scenario)
        self.assertEqual(result.status, "FAIL")
        self.assertEqual(len(result.errors), 2)

    def test_cli_exit_codes_and_json_output(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            exit_default = main([])
        self.assertEqual(exit_default, 0)
        payload = json.loads(buf.getvalue())
        self.assertEqual(payload["task"], "R39-T008")
        self.assertEqual(len(payload["scenarios"]), 3)

        with redirect_stdout(io.StringIO()):
            exit_strict = main(["--fail-on-error"])
        self.assertEqual(exit_strict, 1)


if __name__ == "__main__":
    unittest.main()
