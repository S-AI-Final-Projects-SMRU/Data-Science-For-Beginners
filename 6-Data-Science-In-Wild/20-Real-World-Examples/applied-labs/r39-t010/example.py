"""Local security-scenario rubric checker for Data Science in the Real World.

Simulated local fixture only: uses Python 3 standard library with three fictional
scenarios tied to 6-Data-Science-In-Wild/20-Real-World-Examples/README.md.
No model download, cloud service, GPU, or physical device is used.
"""

from __future__ import annotations

import json
import sys
from typing import Any

REQUIRED_FIELDS = ("asset", "threat", "control", "residual_risk")

THREAT_CONTROL_KEYWORDS: dict[str, tuple[str, ...]] = {
    "credential_exposure": (
        "token",
        "rbac",
        "secret",
        "rotation",
        "signed",
        "auth",
        "least-privilege",
        "key",
    ),
    "demographic_bias": (
        "fairlearn",
        "subgroup",
        "balanced",
        "audit",
        "bias",
        "fairness",
        "representative",
    ),
    "data_poisoning": (
        "checksum",
        "integrity",
        "hash",
        "validation",
        "immutable",
        "access control",
        "audit log",
        "provenance",
        "sign",
    ),
}

SCENARIOS: list[dict[str, str]] = [
    {
        "id": "S1-banking-fraud-pass",
        "lesson_section": "Data Science + Industry",
        "asset": "Real-time banking fraud-scoring API and transaction feature store",
        "threat": (
            "credential_exposure and unauthorized API token replay against the "
            "fraud-scoring endpoint"
        ),
        "control": (
            "Enforce short-lived signed API tokens, secret rotation, and "
            "least-privilege RBAC on the fraud-scoring endpoint"
        ),
        "residual_risk": (
            "A compromised client with a valid short-lived token could still submit "
            "requests until token expiry; mitigated by rate limiting."
        ),
    },
    {
        "id": "S2-research-bias-missing-asset-fail",
        "lesson_section": "Data Science + Research",
        "asset": "",
        "threat": (
            "demographic_bias and subgroup misgendering in automated facial "
            "analysis evaluation"
        ),
        "control": (
            "Audit subgroup error rates across balanced gender and skin-type "
            "datasets using Fairlearn metrics"
        ),
        "residual_risk": (
            "Unrepresented intersectional subgroups may still show accuracy "
            "disparities."
        ),
    },
    {
        "id": "S3-planetary-unrelated-control-review",
        "lesson_section": "Data Science + Sustainability",
        "asset": (
            "Planetary Computer STAC catalog query cache and geospatial "
            "deforestation dataset"
        ),
        "threat": (
            "data_poisoning and unauthorized overwrite of satellite imagery labels "
            "in the geospatial catalog"
        ),
        "control": (
            "Increase dashboard chart font size and export weekly CSV summaries "
            "for stakeholder newsletters"
        ),
        "residual_risk": (
            "Corrupted deforestation labels could propagate into downstream "
            "climate-risk visualizations."
        ),
    },
]

APPLIED_QUESTIONS: list[dict[str, Any]] = [
    {
        "id": "Q1-predict-output",
        "focus": "predict an output",
        "question": (
            "Given S1-banking-fraud-pass with all four fields populated and a "
            "control enforcing short-lived signed API tokens and RBAC against "
            "credential_exposure, what verdict and reason does evaluate_scenario "
            "return?"
        ),
        "expected": {
            "verdict": "PASS",
            "reason": "complete_and_consistent",
        },
        "rationale": (
            "All four structural fields (asset, threat, control, residual_risk) "
            "are non-empty, and the control includes aligned keywords (token, "
            "rbac, signed, rotation) for credential_exposure."
        ),
    },
    {
        "id": "Q2-diagnose-failure",
        "focus": "diagnose a failure",
        "question": (
            "Why does S2-research-bias-missing-asset-fail return FAIL even though "
            "its threat, control, and residual_risk fields are populated and "
            "aligned?"
        ),
        "expected": {
            "verdict": "FAIL",
            "reason": "missing_asset",
            "missing_fields": ["asset"],
        },
        "rationale": (
            "Structural completeness is checked before threat-control alignment; "
            "an empty asset field fails immediately because a control cannot be "
            "scoped without an identified asset."
        ),
    },
    {
        "id": "Q3-boundary-policy",
        "focus": "choose a boundary policy",
        "question": (
            "When a scenario has all four fields populated but the control is "
            "unrelated to the named threat (S3-planetary-unrelated-control-review), "
            "should the automated rubric emit PASS, FAIL, or REVIEW?"
        ),
        "expected": {
            "verdict": "REVIEW",
            "reason": "control_unrelated_to_threat",
        },
        "rationale": (
            "Structural completeness passes, so FAIL is reserved for missing "
            "fields, while PASS would endorse an unaligned control; REVIEW flags "
            "the mismatch for human review of the explanation."
        ),
    },
]


def _normalize_text(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()


def _detect_threat_category(threat_text: str) -> str | None:
    lowered = threat_text.lower()
    for category in THREAT_CONTROL_KEYWORDS:
        if category in lowered:
            return category
    return None


def _is_control_related(threat_text: str, control_text: str) -> tuple[bool, str | None]:
    category = _detect_threat_category(threat_text)
    control_lower = control_text.lower()
    if category is not None:
        keywords = THREAT_CONTROL_KEYWORDS[category]
        matched = any(kw in control_lower for kw in keywords)
        return matched, category

    threat_tokens = {tok for tok in threat_text.lower().split() if len(tok) > 4}
    control_tokens = {tok for tok in control_lower.split() if len(tok) > 4}
    return bool(threat_tokens & control_tokens), None


def evaluate_scenario(scenario: dict[str, Any]) -> dict[str, Any]:
    """Evaluate one security scenario against the structural rubric."""
    scenario_id = _normalize_text(scenario.get("id")) or "unnamed-scenario"
    missing_fields = [
        field for field in REQUIRED_FIELDS if not _normalize_text(scenario.get(field))
    ]

    if "asset" in missing_fields:
        return {
            "id": scenario_id,
            "lesson_section": _normalize_text(scenario.get("lesson_section")),
            "verdict": "FAIL",
            "reason": "missing_asset",
            "missing_fields": missing_fields,
            "threat_category": _detect_threat_category(
                _normalize_text(scenario.get("threat"))
            ),
            "human_review_note": (
                "Structural check failed due to missing asset; human review "
                "cannot assess an unscoped scenario."
            ),
        }

    if missing_fields:
        return {
            "id": scenario_id,
            "lesson_section": _normalize_text(scenario.get("lesson_section")),
            "verdict": "FAIL",
            "reason": "missing_required_field",
            "missing_fields": missing_fields,
            "threat_category": _detect_threat_category(
                _normalize_text(scenario.get("threat"))
            ),
            "human_review_note": (
                "Structural check failed due to missing required field(s)."
            ),
        }

    threat_text = _normalize_text(scenario.get("threat"))
    control_text = _normalize_text(scenario.get("control"))
    related, category = _is_control_related(threat_text, control_text)

    if not related:
        return {
            "id": scenario_id,
            "lesson_section": _normalize_text(scenario.get("lesson_section")),
            "verdict": "REVIEW",
            "reason": "control_unrelated_to_threat",
            "missing_fields": [],
            "threat_category": category,
            "human_review_note": (
                "All structural fields are present, but the control appears "
                "unrelated to the named threat; human review required."
            ),
        }

    return {
        "id": scenario_id,
        "lesson_section": _normalize_text(scenario.get("lesson_section")),
        "verdict": "PASS",
        "reason": "complete_and_consistent",
        "missing_fields": [],
        "threat_category": category,
        "human_review_note": (
            "Structural rubric passed; human review still judges explanation "
            "quality and real-world posture."
        ),
    }


def check_applied_question_1(scenarios: list[dict[str, str]] | None = None) -> dict[str, Any]:
    """Executable check for Q1: predict an output."""
    items = SCENARIOS if scenarios is None else scenarios
    result = evaluate_scenario(items[0])
    expected = APPLIED_QUESTIONS[0]["expected"]
    passed = (
        result["verdict"] == expected["verdict"]
        and result["reason"] == expected["reason"]
    )
    return {
        "id": APPLIED_QUESTIONS[0]["id"],
        "passed": passed,
        "expected": expected,
        "actual": {"verdict": result["verdict"], "reason": result["reason"]},
    }


def check_applied_question_2(scenarios: list[dict[str, str]] | None = None) -> dict[str, Any]:
    """Executable check for Q2: diagnose a failure."""
    items = SCENARIOS if scenarios is None else scenarios
    result = evaluate_scenario(items[1])
    expected = APPLIED_QUESTIONS[1]["expected"]
    passed = (
        result["verdict"] == expected["verdict"]
        and result["reason"] == expected["reason"]
        and result["missing_fields"] == expected["missing_fields"]
    )
    return {
        "id": APPLIED_QUESTIONS[1]["id"],
        "passed": passed,
        "expected": expected,
        "actual": {
            "verdict": result["verdict"],
            "reason": result["reason"],
            "missing_fields": result["missing_fields"],
        },
    }


def check_applied_question_3(scenarios: list[dict[str, str]] | None = None) -> dict[str, Any]:
    """Executable check for Q3: choose a boundary policy."""
    items = SCENARIOS if scenarios is None else scenarios
    result = evaluate_scenario(items[2])
    expected = APPLIED_QUESTIONS[2]["expected"]
    passed = (
        result["verdict"] == expected["verdict"]
        and result["reason"] == expected["reason"]
    )
    return {
        "id": APPLIED_QUESTIONS[2]["id"],
        "passed": passed,
        "expected": expected,
        "actual": {"verdict": result["verdict"], "reason": result["reason"]},
    }


def run_rubric_suite(scenarios: list[dict[str, str]] | None = None) -> dict[str, Any]:
    """Run the rubric checker and applied-question checks on local fixtures."""
    items = SCENARIOS if scenarios is None else scenarios
    results = [evaluate_scenario(item) for item in items]
    verdicts = [entry["verdict"] for entry in results]
    question_checks = [
        check_applied_question_1(items),
        check_applied_question_2(items),
        check_applied_question_3(items),
    ]
    return {
        "simulation": True,
        "total": len(results),
        "pass_count": verdicts.count("PASS"),
        "fail_count": verdicts.count("FAIL"),
        "review_count": verdicts.count("REVIEW"),
        "results": results,
        "applied_question_checks": question_checks,
    }


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint that prints JSON report and fails if any check fails."""
    _ = argv
    report = run_rubric_suite()
    print(json.dumps(report, indent=2))
    all_questions_passed = all(q["passed"] for q in report["applied_question_checks"])
    expected_counts = (
        report["total"] == 3
        and report["pass_count"] == 1
        and report["fail_count"] == 1
        and report["review_count"] == 1
    )
    return 0 if (all_questions_passed and expected_counts) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
