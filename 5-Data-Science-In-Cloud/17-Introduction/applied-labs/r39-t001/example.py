"""Runnable concept example: Cloud data science security-scenario rubric checker.

Tied to `5-Data-Science-In-Cloud/17-Introduction/README.md` ("Why Choose the Cloud
for Data Science? -> Security" and "Examples of Data Science in the Cloud").

This local-only example encodes fictional cloud data science scenarios using four
structural fields (`asset`, `threat`, `control`, `residual_risk`) and checks them
against a deterministic structural rubric:
- Missing/empty required fields (such as a missing `asset`) -> FAIL.
- Complete fields where `control` does not address the named `threat` -> NEEDS_REVIEW.
- Complete fields with threat-aligned `control` -> PASS.

Limitations:
- Uses a local keyword/topic heuristic (no cloud APIs, LLMs, or external services).
- Human review is still required to judge explanation quality and domain accuracy.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Mapping, Sequence

REQUIRED_FIELDS: tuple[str, ...] = ("asset", "threat", "control", "residual_risk")

# Local structural mapping from threat topics to expected control concepts.
# This is an offline simulation heuristic, not a semantic security audit.
THREAT_TOPIC_RULES: dict[str, dict[str, tuple[str, ...]]] = {
    "unauthorized_access": {
        "threat_keywords": (
            "unauthorized",
            "credential",
            "token",
            "key",
            "sas",
            "login",
            "privilege",
            "iam",
        ),
        "control_keywords": (
            "rbac",
            "least-privilege",
            "least privilege",
            "vault",
            "key",
            "token",
            "sas",
            "mfa",
            "auth",
            "identity",
            "access",
        ),
    },
    "data_leakage": {
        "threat_keywords": (
            "leak",
            "leakage",
            "exfiltration",
            "exposure",
            "unencrypted",
            "sensitive",
            "phi",
            "pii",
        ),
        "control_keywords": (
            "encrypt",
            "encryption",
            "tls",
            "mask",
            "anonymiz",
            "private",
            "network",
            "firewall",
            "rbac",
            "access",
        ),
    },
    "tampering": {
        "threat_keywords": (
            "tamper",
            "tampering",
            "injection",
            "corrupt",
            "integrity",
            "unvalidated",
            "modify",
        ),
        "control_keywords": (
            "validat",
            "schema",
            "sign",
            "hash",
            "audit",
            "immutable",
            "integrity",
            "rbac",
            "checksum",
        ),
    },
    "availability": {
        "threat_keywords": (
            "outage",
            "availability",
            "dos",
            "denial",
            "flood",
            "exhaustion",
            "downtime",
        ),
        "control_keywords": (
            "rate",
            "throttl",
            "backup",
            "replica",
            "autoscale",
            "redundan",
            "failover",
            "quota",
        ),
    },
}

HUMAN_REVIEW_NOTE = (
    "Automated checker verifies structural completeness and keyword alignment only; "
    "human review is required to judge explanation quality."
)


@dataclass(frozen=True)
class RubricResult:
    """Structured rubric evaluation output for a single security scenario."""

    scenario_id: str
    lesson_section: str
    status: str
    missing_fields: list[str]
    matched_threat_topics: list[str]
    matched_control_keywords: list[str]
    reasons: list[str]
    human_review_note: str


def build_default_scenarios() -> list[dict[str, str]]:
    """Return three fictional scenarios tied to Lesson 17 sections."""
    return [
        {
            "scenario_id": "sentiment-streaming",
            "lesson_section": "Real-time social media sentiment analysis",
            "asset": "Event Hub ingestion stream and Stream Analytics sentiment output sink",
            "threat": "Unauthorized access via leaked Twitter API or Event Hub SAS token",
            "control": (
                "Store API keys in a managed vault, enforce least-privilege SAS policies, "
                "and require TLS in transit"
            ),
            "residual_risk": (
                "Low: compromised downstream dashboard if token rotation is delayed"
            ),
        },
        {
            "scenario_id": "medical-papers-nlp",
            "lesson_section": "Scientific papers analysis",
            "asset": "Text Analytics for Health pipeline and Cosmos DB paper-insights store",
            "threat": "Data leakage or unencrypted exposure of sensitive medical research extracts",
            "control": (
                "Encrypt data at rest and in transit with TLS, restrict Cosmos DB with RBAC "
                "and private network rules, and anonymize patient identifiers"
            ),
            "residual_risk": (
                "Low-to-medium: authorized analyst could export aggregated insights outside "
                "the workspace"
            ),
        },
        {
            "scenario_id": "cloud-ml-storage",
            "lesson_section": "Why Choose the Cloud for Data Science? (Security & Data Integration)",
            "asset": "Azure Data Lake Storage raw dataset and Data Factory integration pipeline",
            "threat": "Data tampering or unvalidated schema injection during cloud data integration",
            "control": (
                "Enforce schema validation in Data Factory, enable immutable storage audit logs, "
                "and restrict write access via RBAC"
            ),
            "residual_risk": (
                "Medium: upstream source corruption before ingestion still requires human "
                "data-quality review"
            ),
        },
    ]


def _normalize_text(value: Any) -> str:
    if not isinstance(value, str):
        return ""
    return value.strip()


def evaluate_scenario(scenario: Mapping[str, Any]) -> RubricResult:
    """Evaluate one security scenario against the structural rubric.

    Rules:
    1. Every field in REQUIRED_FIELDS must be a non-empty string -> else FAIL.
    2. At least one recognized threat topic must match the `threat` text, and the
       `control` text must include at least one expected control keyword for that
       topic -> else NEEDS_REVIEW.
    3. Otherwise -> PASS.
    """
    scenario_id = _normalize_text(scenario.get("scenario_id")) or "unnamed-scenario"
    lesson_section = _normalize_text(scenario.get("lesson_section")) or "unspecified"

    missing_fields = [
        field for field in REQUIRED_FIELDS if not _normalize_text(scenario.get(field))
    ]
    if missing_fields:
        return RubricResult(
            scenario_id=scenario_id,
            lesson_section=lesson_section,
            status="FAIL",
            missing_fields=missing_fields,
            matched_threat_topics=[],
            matched_control_keywords=[],
            reasons=[
                f"Missing or empty required field(s): {', '.join(missing_fields)}"
            ],
            human_review_note=HUMAN_REVIEW_NOTE,
        )

    threat_text = _normalize_text(scenario["threat"]).lower()
    control_text = _normalize_text(scenario["control"]).lower()

    matched_topics: list[str] = []
    expected_control_keywords: list[str] = []
    for topic, rule in THREAT_TOPIC_RULES.items():
        if any(kw in threat_text for kw in rule["threat_keywords"]):
            matched_topics.append(topic)
            expected_control_keywords.extend(rule["control_keywords"])

    if not matched_topics:
        return RubricResult(
            scenario_id=scenario_id,
            lesson_section=lesson_section,
            status="NEEDS_REVIEW",
            missing_fields=[],
            matched_threat_topics=[],
            matched_control_keywords=[],
            reasons=[
                "Threat does not match a known local rubric topic; flagged for human review."
            ],
            human_review_note=HUMAN_REVIEW_NOTE,
        )

    matched_controls = sorted(
        {kw for kw in expected_control_keywords if kw in control_text}
    )
    if not matched_controls:
        return RubricResult(
            scenario_id=scenario_id,
            lesson_section=lesson_section,
            status="NEEDS_REVIEW",
            missing_fields=[],
            matched_threat_topics=matched_topics,
            matched_control_keywords=[],
            reasons=[
                "Control appears unrelated to the named threat; flagged for human review."
            ],
            human_review_note=HUMAN_REVIEW_NOTE,
        )

    return RubricResult(
        scenario_id=scenario_id,
        lesson_section=lesson_section,
        status="PASS",
        missing_fields=[],
        matched_threat_topics=matched_topics,
        matched_control_keywords=matched_controls,
        reasons=["All required fields present and control aligns with named threat."],
        human_review_note=HUMAN_REVIEW_NOTE,
    )


def evaluate_scenarios(scenarios: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Evaluate a sequence of scenarios and return a structured summary."""
    results = [asdict(evaluate_scenario(item)) for item in scenarios]
    counts = {
        "PASS": sum(1 for item in results if item["status"] == "PASS"),
        "FAIL": sum(1 for item in results if item["status"] == "FAIL"),
        "NEEDS_REVIEW": sum(1 for item in results if item["status"] == "NEEDS_REVIEW"),
    }
    return {
        "total": len(results),
        "counts": counts,
        "all_passed": counts["PASS"] == len(results) and len(results) > 0,
        "results": results,
    }


def _parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Evaluate cloud data science security scenarios against a local structural rubric."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=None,
        help="Optional path to a JSON file containing a list of scenario objects.",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit with code 1 if any scenario has status FAIL or NEEDS_REVIEW.",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entrypoint for the local security-scenario rubric checker."""
    args = _parse_args(argv)
    if args.input is not None:
        raw = json.loads(args.input.read_text(encoding="utf-8"))
        if not isinstance(raw, list):
            print("Input JSON must be a list of scenario objects.", file=sys.stderr)
            return 2
        scenarios = raw
    else:
        scenarios = build_default_scenarios()

    summary = evaluate_scenarios(scenarios)
    print(json.dumps(summary, indent=2))
    if args.strict and not summary["all_passed"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
