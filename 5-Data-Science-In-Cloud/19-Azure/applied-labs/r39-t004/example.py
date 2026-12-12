"""Local security-scenario rubric checker with intermediate state trace.

Simulates structural rubric evaluation for three fictional security scenarios
tied to ``5-Data-Science-In-Cloud/19-Azure/README.md`` (Azure ML SDK).
Uses Python 3 standard library only; no Azure ML SDK, cloud account, model
download, or GPU is required.

Automated checks verify only structural completeness and deterministic
threat-control alignment. Human review is still required to judge explanation
quality and real cloud security posture.
"""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import re
import sys
from typing import Any


REQUIRED_FIELDS = ("asset", "threat", "control", "residual_risk")

# Deterministic mapping from threat categories to expected threat/control
# alignment keywords for the local Azure ML SDK rubric fixture.
THREAT_CONTROL_TAXONOMY: dict[str, dict[str, tuple[str, ...]]] = {
    "credential_access": {
        "threat_terms": (
            "unauthorized",
            "credential",
            "config",
            "service principal",
            "workspace access",
        ),
        "control_terms": (
            "rbac",
            "least-privilege",
            "key vault",
            "managed identity",
            "secret",
            "authentication",
        ),
    },
    "data_integrity": {
        "threat_terms": (
            "poisoned",
            "tampered",
            "training dataset",
            "altering",
            "labels",
        ),
        "control_terms": (
            "versioning",
            "checksum",
            "validation",
            "hash",
            "audit",
            "immutable",
        ),
    },
    "endpoint_transport_auth": {
        "threat_terms": (
            "unauthenticated",
            "endpoint",
            "eavesdropping",
            "in transit",
            "rest",
            "payload",
        ),
        "control_terms": (
            "tls",
            "https",
            "api key",
            "token",
            "auth",
            "authentication",
            "private endpoint",
        ),
    },
}

EXPECTED_STEPS = (
    "normalize_fields",
    "check_completeness",
    "check_control_relevance",
    "finalize_verdict",
)


@dataclass(frozen=True)
class SecurityScenario:
    """Fictional security scenario tied to a section of the Azure ML SDK lesson."""

    scenario_id: str
    lesson_section: str
    asset: str
    threat: str
    control: str
    residual_risk: str
    simulation_note: str = "Fictional local fixture; no live Azure ML service."


def build_default_scenarios() -> list[SecurityScenario]:
    """Return the three fictional scenarios for the 19-Azure lesson."""
    return [
        SecurityScenario(
            scenario_id="S1-workspace-rbac-pass",
            lesson_section="2.1 / 2.5.1 Setup Workspace, experiment, compute cluster and dataset",
            asset="Azure ML workspace config.json and compute cluster (heart-f-cluster)",
            threat="Unauthorized workspace access or credential exposure via leaked config or service principal",
            control=(
                "Enforce Azure RBAC least-privilege roles and store workspace credentials "
                "in Azure Key Vault instead of plaintext config files"
            ),
            residual_risk="Low — misconfigured role assignments remain possible and require periodic access review",
        ),
        SecurityScenario(
            scenario_id="S2-missing-asset-fail",
            lesson_section="2.5.2 AutoML Configuration and training",
            asset="",
            threat="Poisoned or tampered heart-failure training dataset altering AutoML classification labels",
            control="Enable dataset versioning and checksum validation before submitting the AutoML run",
            residual_risk="Medium — upstream clinical data collection errors are outside Azure ML versioning scope",
        ),
        SecurityScenario(
            scenario_id="S3-unrelated-control-review",
            lesson_section="3.2 / 3.3 Model Deployment and Endpoint Consumption",
            asset="Deployed AciWebservice REST endpoint (automl-hf-sdk) scoring patient records",
            threat="Unauthenticated REST endpoint invocation and eavesdropping on patient prediction payloads in transit",
            control="Configure AutoML early stopping and set experiment_timeout_minutes to 20 during model training",
            residual_risk="High — training timeout settings do not protect the deployed HTTP inference endpoint",
        ),
    ]


def _tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9_-]+", text.lower())


def _match_categories(text: str, field_key: str) -> list[str]:
    lowered = text.lower()
    matched: list[str] = []
    for category, terms in THREAT_CONTROL_TAXONOMY.items():
        if any(term in lowered for term in terms[field_key]):
            matched.append(category)
    return matched


def evaluate_scenario(scenario: SecurityScenario | dict[str, Any]) -> dict[str, Any]:
    """Evaluate a scenario against the structural rubric and record state trace."""
    raw = asdict(scenario) if isinstance(scenario, SecurityScenario) else dict(scenario)
    scenario_id = str(raw.get("scenario_id", "unnamed-scenario"))
    trace: list[dict[str, Any]] = []

    # Step 1: Normalize fields
    normalized = {
        field: str(raw.get(field, "") or "").strip() for field in REQUIRED_FIELDS
    }
    present_fields = [f for f in REQUIRED_FIELDS if normalized[f]]
    missing_fields = [f for f in REQUIRED_FIELDS if not normalized[f]]
    trace.append(
        {
            "step_index": 1,
            "step": "normalize_fields",
            "scenario_id": scenario_id,
            "present_fields": present_fields,
            "missing_fields": missing_fields,
            "token_counts": {f: len(_tokenize(normalized[f])) for f in REQUIRED_FIELDS},
        }
    )

    # Step 2: Check structural completeness
    has_asset = "asset" not in missing_fields
    is_complete = len(missing_fields) == 0
    trace.append(
        {
            "step_index": 2,
            "step": "check_completeness",
            "scenario_id": scenario_id,
            "has_asset": has_asset,
            "is_complete": is_complete,
            "missing_fields": list(missing_fields),
        }
    )

    # Step 3: Check deterministic threat-control alignment
    threat_categories = _match_categories(normalized["threat"], "threat_terms")
    control_categories = _match_categories(normalized["control"], "control_terms")
    shared_categories = sorted(set(threat_categories) & set(control_categories))
    control_aligned = bool(shared_categories)
    trace.append(
        {
            "step_index": 3,
            "step": "check_control_relevance",
            "scenario_id": scenario_id,
            "threat_categories": threat_categories,
            "control_categories": control_categories,
            "shared_categories": shared_categories,
            "control_aligned": control_aligned,
        }
    )

    # Step 4: Finalize rubric verdict
    reasons: list[str] = []
    if not is_complete:
        verdict = "FAIL"
        review_required = False
        reasons.append(f"Missing required field(s): {', '.join(missing_fields)}")
    elif not control_aligned:
        verdict = "REVIEW"
        review_required = True
        reasons.append(
            "Control is unrelated to the named threat category; flagged for human review"
        )
    else:
        verdict = "PASS"
        review_required = False
        reasons.append(
            f"All required fields present and control aligns with threat ({', '.join(shared_categories)})"
        )

    trace.append(
        {
            "step_index": 4,
            "step": "finalize_verdict",
            "scenario_id": scenario_id,
            "verdict": verdict,
            "review_required": review_required,
            "reasons": list(reasons),
        }
    )

    result = {
        "scenario_id": scenario_id,
        "lesson_section": raw.get("lesson_section", ""),
        "verdict": verdict,
        "review_required": review_required,
        "reasons": reasons,
        "human_review_note": (
            "Automated rubric checks structure and keyword alignment only; "
            "human review judges explanation quality."
        ),
        "simulation": True,
        "trace": trace,
    }
    verify_state_trace_invariant(result)
    return result


def verify_state_trace_invariant(result: dict[str, Any]) -> None:
    """Assert the invariant linking intermediate state trace to final output.

    Raises ValueError if any intermediate state contradicts the final verdict.
    """
    trace = result.get("trace")
    if not isinstance(trace, list) or len(trace) != len(EXPECTED_STEPS):
        raise ValueError(
            f"Expected {len(EXPECTED_STEPS)} trace steps, got {len(trace) if isinstance(trace, list) else type(trace).__name__}"
        )

    steps = tuple(entry.get("step") for entry in trace)
    if steps != EXPECTED_STEPS:
        raise ValueError(f"Unexpected step sequence: {steps}")

    scenario_id = result.get("scenario_id")
    for idx, entry in enumerate(trace, start=1):
        if entry.get("step_index") != idx:
            raise ValueError(f"Step index mismatch at {idx}: {entry.get('step_index')}")
        if entry.get("scenario_id") != scenario_id:
            raise ValueError(
                f"Scenario ID drift in trace step {idx}: {entry.get('scenario_id')} != {scenario_id}"
            )

    step1, step2, step3, step4 = trace
    if bool(step1["missing_fields"]) == step2["is_complete"]:
        raise ValueError("Invariant violated: step1 missing_fields disagrees with step2 is_complete")

    if ("asset" not in step1["missing_fields"]) != step2["has_asset"]:
        raise ValueError("Invariant violated: step1 asset presence disagrees with step2 has_asset")

    if not step2["is_complete"]:
        expected_verdict = "FAIL"
        expected_review = False
    elif not step3["control_aligned"]:
        expected_verdict = "REVIEW"
        expected_review = True
    else:
        expected_verdict = "PASS"
        expected_review = False

    if result.get("verdict") != expected_verdict or step4.get("verdict") != expected_verdict:
        raise ValueError(
            f"Invariant violated: expected verdict {expected_verdict}, got "
            f"result={result.get('verdict')} step4={step4.get('verdict')}"
        )

    if (
        result.get("review_required") != expected_review
        or step4.get("review_required") != expected_review
    ):
        raise ValueError(
            f"Invariant violated: expected review_required={expected_review}, got "
            f"result={result.get('review_required')} step4={step4.get('review_required')}"
        )


def evaluate_all(scenarios: list[SecurityScenario] | None = None) -> dict[str, Any]:
    """Evaluate all scenarios and return a summary report."""
    items = scenarios if scenarios is not None else build_default_scenarios()
    results = [evaluate_scenario(item) for item in items]
    summary = {
        "total": len(results),
        "pass_count": sum(1 for r in results if r["verdict"] == "PASS"),
        "fail_count": sum(1 for r in results if r["verdict"] == "FAIL"),
        "review_count": sum(1 for r in results if r["verdict"] == "REVIEW"),
        "simulation": True,
        "results": results,
    }
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run local security-scenario rubric checks for 19-Azure."
    )
    parser.add_argument(
        "--input-json",
        type=Path,
        default=None,
        help="Optional path to a JSON file containing a list of scenario objects.",
    )
    args = parser.parse_args(argv)

    if args.input_json is not None:
        raw_items = json.loads(args.input_json.read_text(encoding="utf-8"))
        results = [evaluate_scenario(item) for item in raw_items]
        report = {
            "total": len(results),
            "pass_count": sum(1 for r in results if r["verdict"] == "PASS"),
            "fail_count": sum(1 for r in results if r["verdict"] == "FAIL"),
            "review_count": sum(1 for r in results if r["verdict"] == "REVIEW"),
            "simulation": True,
            "results": results,
        }
    else:
        report = evaluate_all()

    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
