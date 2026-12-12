"""R39-T008: Security-scenario rubric checker with failure and recovery example.

Bounded local simulation for `5-Data-Science-In-Cloud/17-Introduction`.
Evaluates fictional cloud data-science security scenarios against a structural
rubric (asset, threat, control, residual_risk). Does not connect to any cloud
provider, download models, or replace human review of prose explanations.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from typing import Any

REQUIRED_FIELDS = ("asset", "threat", "control", "residual_risk")

# Known threat -> set of structurally relevant controls (local fixture mapping).
THREAT_CONTROL_MAP: dict[str, set[str]] = {
    "unauthenticated_stream_injection": {
        "token_auth_and_schema_validation",
        "sas_token_rotation_and_ip_allowlist",
    },
    "unauthorized_cosmosdb_read": {
        "rbac_least_privilege_and_tls",
        "managed_identity_and_firewall_rules",
    },
    "data_exfiltration_in_transit": {
        "tls_1_2_enforcement_and_private_endpoint",
        "vpn_tunnel_and_storage_encryption",
    },
}


@dataclass(frozen=True)
class RubricResult:
    """Structured result from evaluating a single security scenario."""

    scenario_id: str
    status: str  # "PASS", "FAIL", or "FLAG_FOR_REVIEW"
    passed: bool
    needs_human_review: bool
    errors: list[str]
    warnings: list[str]
    explanation: str


def evaluate_scenario(scenario: dict[str, Any]) -> RubricResult:
    """Evaluate one security scenario against the structural rubric.

    Rules:
    - Missing or blank `asset`, `threat`, `control`, or `residual_risk` -> FAIL.
    - All required fields present, but `control` is not mapped to `threat` -> FLAG_FOR_REVIEW.
    - All required fields present and `control` matches `threat` -> PASS
      (human review still judges the quality of the prose explanation).
    """
    scenario_id = str(scenario.get("scenario_id", "<unknown>")).strip() or "<unknown>"
    errors: list[str] = []
    warnings: list[str] = []

    for field_name in REQUIRED_FIELDS:
        value = scenario.get(field_name)
        if not isinstance(value, str) or not value.strip():
            errors.append(
                f"Missing or empty '{field_name}' field; cannot verify structural coverage."
            )

    if errors:
        return RubricResult(
            scenario_id=scenario_id,
            status="FAIL",
            passed=False,
            needs_human_review=True,
            errors=errors,
            warnings=warnings,
            explanation=(
                f"Scenario '{scenario_id}' failed structural validation: "
                + " ".join(errors)
            ),
        )

    threat = scenario["threat"].strip()
    control = scenario["control"].strip()
    allowed_controls = THREAT_CONTROL_MAP.get(threat, set())

    if control not in allowed_controls:
        warnings.append(
            f"Control '{control}' is not mapped to threat '{threat}' in the local rubric."
        )
        return RubricResult(
            scenario_id=scenario_id,
            status="FLAG_FOR_REVIEW",
            passed=False,
            needs_human_review=True,
            errors=[],
            warnings=warnings,
            explanation=(
                f"Scenario '{scenario_id}' is structurally complete but flagged for "
                f"human review because control '{control}' is unrelated to threat '{threat}'."
            ),
        )

    return RubricResult(
        scenario_id=scenario_id,
        status="PASS",
        passed=True,
        needs_human_review=True,
        errors=[],
        warnings=[],
        explanation=(
            f"Scenario '{scenario_id}' passed structural rubric checks; "
            "human review still judges the residual-risk explanation."
        ),
    )


def default_scenarios() -> list[dict[str, str]]:
    """Return three fictional scenarios tied to Lesson 17 (Data Science in the Cloud)."""
    return [
        {
            "scenario_id": "scenario-1-realtime-sentiment-pass",
            "lesson_section": "Real-time social media sentiment analysis",
            "asset": "Simulated Event Hub and Stream Analytics sentiment pipeline",
            "threat": "unauthenticated_stream_injection",
            "control": "token_auth_and_schema_validation",
            "residual_risk": (
                "Low (simulated): malformed events are routed to a local dead-letter "
                "log; human review must verify token rotation cadence."
            ),
        },
        {
            "scenario_id": "scenario-2-scientific-papers-missing-asset-fail",
            "lesson_section": "Scientific papers analysis",
            "asset": "",
            "threat": "unauthorized_cosmosdb_read",
            "control": "rbac_least_privilege_and_tls",
            "residual_risk": (
                "Medium (simulated): read scope is assumed restricted, but missing "
                "asset prevents verifying which store is covered."
            ),
        },
        {
            "scenario_id": "scenario-3-cloud-integration-unrelated-control-flag",
            "lesson_section": "Why Choose the Cloud for Data Science (Data Integration)",
            "asset": "Simulated Azure Data Lake Storage and Data Factory pipeline",
            "threat": "data_exfiltration_in_transit",
            "control": "dashboard_color_palette_standardization",
            "residual_risk": (
                "High (simulated): transport encryption is not addressed by UI "
                "styling; flagged for human review."
            ),
        },
    ]


def run_failure_and_recovery_demo() -> dict[str, Any]:
    """Run the 3 rubric scenarios plus an explicit invalid-input failure and recovery."""
    scenarios = default_scenarios()
    scenario_results = [asdict(evaluate_scenario(item)) for item in scenarios]

    # Failure & recovery sequence:
    # 1. Invalid input (missing asset from scenario 2) -> FAIL with explanation
    # 2. Next valid input (recovered scenario 2 with asset populated) -> PASS
    invalid_input = scenarios[1]
    recovered_input = {
        **invalid_input,
        "scenario_id": "scenario-2-scientific-papers-recovered",
        "asset": "Simulated Cosmos DB and Text Analytics paper store",
        "residual_risk": (
            "Low (simulated): Cosmos DB and Text Analytics paper store is now "
            "explicitly named and covered by least-privilege RBAC and TLS; human "
            "review verifies IAM role assignments."
        ),
    }

    failure_step = asdict(evaluate_scenario(invalid_input))
    recovery_step = asdict(evaluate_scenario(recovered_input))

    return {
        "task": "R39-T008",
        "simulation_note": (
            "Local fictional fixtures only; no real cloud services, credentials, "
            "or automated prose grading are used."
        ),
        "scenarios": scenario_results,
        "failure_and_recovery": {
            "invalid_input_result": failure_step,
            "recovered_input_result": recovery_step,
            "recovered": (not failure_step["passed"]) and recovery_step["passed"],
        },
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Evaluate fictional cloud security scenarios against a structural rubric."
    )
    parser.add_argument(
        "--fail-on-error",
        action="store_true",
        help="Exit with code 1 if any evaluated scenario has status FAIL.",
    )
    args = parser.parse_args(argv)

    report = run_failure_and_recovery_demo()
    print(json.dumps(report, indent=2))

    if args.fail_on_error and any(
        item["status"] == "FAIL" for item in report["scenarios"]
    ):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
