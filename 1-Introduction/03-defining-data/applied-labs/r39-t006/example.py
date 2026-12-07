"""Local simulation of a security-scenario rubric checker for Defining Data.

Demonstrates R39-T006's refactoring focus:
1. A correct monolithic baseline (`evaluate_rubric_baseline`).
2. Extraction of one named responsibility (`assess_threat_control_alignment`).
3. A refactored implementation (`evaluate_rubric`) preserving the exact contract.
4. Before/after equivalence verification (`verify_before_after_equivalence`).

This module uses Python 3 standard library only and deterministic local fixtures.
It checks structural completeness and keyword-domain alignment only; human review
is required to judge explanation quality.
"""

from __future__ import annotations

import json
import re
from typing import Any

REQUIRED_FIELDS: tuple[str, ...] = ("asset", "threat", "control", "residual-risk")

# Deterministic local domain-keyword map used only to simulate structural
# threat-control alignment checks. This is not semantic or LLM evaluation.
DOMAIN_KEYWORDS: dict[str, frozenset[str]] = {
    "access_and_schema": frozenset(
        {
            "access",
            "account",
            "audit",
            "column",
            "database",
            "export",
            "permission",
            "query",
            "queries",
            "role",
            "schema",
            "tampering",
            "validation",
        }
    ),
    "integrity_and_logs": frozenset(
        {
            "append",
            "file",
            "files",
            "hash",
            "hashing",
            "injection",
            "integrity",
            "log",
            "logs",
            "marker",
            "markers",
            "permission",
            "permissions",
            "sensor",
            "sha",
            "tampering",
        }
    ),
    "api_and_transport": frozenset(
        {
            "api",
            "auth",
            "authentication",
            "credential",
            "credentials",
            "encryption",
            "feed",
            "https",
            "interception",
            "json",
            "key",
            "keys",
            "leakage",
            "payload",
            "rotation",
            "tls",
            "token",
            "transit",
        }
    ),
}

DEFAULT_SCENARIOS: list[dict[str, str]] = [
    {
        "id": "scenario-1-structured-db",
        "data_category": "Structured / Quantitative & Qualitative",
        "asset": "Customer spreadsheet table (structured relational rows and columns)",
        "threat": "Unauthorized export or schema tampering of customer phone number and earnings columns",
        "control": "Role-based access control on database queries and column-level schema validation rules",
        "residual-risk": "Low: authorized query accounts could still misuse access, requiring periodic audit-log review",
    },
    {
        "id": "scenario-2-unstructured-sensor",
        "data_category": "Unstructured / Raw Sensor Data",
        "asset": "",
        "threat": "Sensor log tampering or injection of malformed 'e' error markers into unstructured text files",
        "control": "Append-only file permissions and SHA-256 integrity hashing on collected sensor text files",
        "residual-risk": "High: without a named asset boundary, integrity controls cannot be verified across all log files",
    },
    {
        "id": "scenario-3-semi-structured-json",
        "data_category": "Semi-structured / JSON API Feed",
        "asset": "Hourly smartwatch heart-rate JSON feed from external API",
        "threat": "API credential leakage and unauthorized JSON payload interception in transit",
        "control": "Daily office printer paper shredding and physical badge check at reception",
        "residual-risk": "High: physical office controls do not mitigate API credential leakage or in-transit JSON interception",
    },
]


def _tokenize(text: str) -> set[str]:
    """Return lowercase alphanumeric tokens from text."""
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def _missing_required_fields(scenario: dict[str, Any]) -> list[str]:
    """Return required rubric field names that are missing or blank."""
    missing: list[str] = []
    for field in REQUIRED_FIELDS:
        value = scenario.get(field)
        if not isinstance(value, str) or not value.strip():
            missing.append(field)
    return missing


def evaluate_scenario_baseline(scenario: dict[str, Any]) -> dict[str, Any]:
    """Evaluate one scenario using the monolithic baseline implementation."""
    scenario_id = str(scenario.get("id", "unknown-scenario"))
    missing = _missing_required_fields(scenario)
    if missing:
        return {
            "id": scenario_id,
            "status": "FAIL",
            "missing_fields": missing,
            "alignment_matched_domains": [],
            "reason": f"Missing required rubric field(s): {', '.join(missing)}.",
            "requires_human_review": True,
        }

    threat_tokens = _tokenize(scenario["threat"])
    control_tokens = _tokenize(scenario["control"])

    matched_domains: list[str] = []
    for domain, keywords in sorted(DOMAIN_KEYWORDS.items()):
        if (threat_tokens & keywords) and (control_tokens & keywords):
            matched_domains.append(domain)

    if not matched_domains:
        return {
            "id": scenario_id,
            "status": "REVIEW",
            "missing_fields": [],
            "alignment_matched_domains": [],
            "reason": "Control appears unrelated to the named threat; flagged for human review.",
            "requires_human_review": True,
        }

    return {
        "id": scenario_id,
        "status": "PASS",
        "missing_fields": [],
        "alignment_matched_domains": matched_domains,
        "reason": "Complete structural rubric with aligned control; human review still judges explanation quality.",
        "requires_human_review": True,
    }


def evaluate_rubric_baseline(scenarios: list[dict[str, Any]]) -> dict[str, Any]:
    """Run the monolithic baseline rubric checker over a list of scenarios."""
    results = [evaluate_scenario_baseline(item) for item in scenarios]
    return {
        "task": "R39-T006",
        "lesson": "1-Introduction/03-defining-data",
        "simulation": True,
        "total": len(results),
        "pass_count": sum(1 for r in results if r["status"] == "PASS"),
        "fail_count": sum(1 for r in results if r["status"] == "FAIL"),
        "review_count": sum(1 for r in results if r["status"] == "REVIEW"),
        "human_review_note": (
            "Automated rubric verifies structural completeness and keyword-domain alignment only; "
            "human review judges explanation quality."
        ),
        "results": results,
    }


def assess_threat_control_alignment(threat: str, control: str) -> dict[str, Any]:
    """Extracted named responsibility: check structural threat-control alignment.

    Compares normalized tokens from `threat` and `control` against deterministic
    local security-domain keyword sets. Returns matched domains and boolean status.
    """
    threat_tokens = _tokenize(threat)
    control_tokens = _tokenize(control)

    matched_domains = [
        domain
        for domain, keywords in sorted(DOMAIN_KEYWORDS.items())
        if (threat_tokens & keywords) and (control_tokens & keywords)
    ]
    return {
        "aligned": bool(matched_domains),
        "matched_domains": matched_domains,
    }


def evaluate_scenario(scenario: dict[str, Any]) -> dict[str, Any]:
    """Refactored scenario evaluator delegating alignment to `assess_threat_control_alignment`."""
    scenario_id = str(scenario.get("id", "unknown-scenario"))
    missing = _missing_required_fields(scenario)
    if missing:
        return {
            "id": scenario_id,
            "status": "FAIL",
            "missing_fields": missing,
            "alignment_matched_domains": [],
            "reason": f"Missing required rubric field(s): {', '.join(missing)}.",
            "requires_human_review": True,
        }

    alignment = assess_threat_control_alignment(scenario["threat"], scenario["control"])
    if not alignment["aligned"]:
        return {
            "id": scenario_id,
            "status": "REVIEW",
            "missing_fields": [],
            "alignment_matched_domains": [],
            "reason": "Control appears unrelated to the named threat; flagged for human review.",
            "requires_human_review": True,
        }

    return {
        "id": scenario_id,
        "status": "PASS",
        "missing_fields": [],
        "alignment_matched_domains": alignment["matched_domains"],
        "reason": "Complete structural rubric with aligned control; human review still judges explanation quality.",
        "requires_human_review": True,
    }


def evaluate_rubric(scenarios: list[dict[str, Any]]) -> dict[str, Any]:
    """Refactored rubric checker preserving the exact baseline contract."""
    results = [evaluate_scenario(item) for item in scenarios]
    return {
        "task": "R39-T006",
        "lesson": "1-Introduction/03-defining-data",
        "simulation": True,
        "total": len(results),
        "pass_count": sum(1 for r in results if r["status"] == "PASS"),
        "fail_count": sum(1 for r in results if r["status"] == "FAIL"),
        "review_count": sum(1 for r in results if r["status"] == "REVIEW"),
        "human_review_note": (
            "Automated rubric verifies structural completeness and keyword-domain alignment only; "
            "human review judges explanation quality."
        ),
        "results": results,
    }


def verify_before_after_equivalence(scenarios: list[dict[str, Any]]) -> dict[str, Any]:
    """Prove that the baseline and refactored evaluators produce identical outputs."""
    baseline = evaluate_rubric_baseline(scenarios)
    refactored = evaluate_rubric(scenarios)
    return {
        "equivalent": baseline == refactored,
        "extracted_responsibility": "assess_threat_control_alignment",
        "baseline": baseline,
        "refactored": refactored,
    }


def main() -> int:
    """Run the local fixture rubric check and print JSON output."""
    verification = verify_before_after_equivalence(DEFAULT_SCENARIOS)
    output = {
        **verification["refactored"],
        "extracted_responsibility": verification["extracted_responsibility"],
        "before_after_equivalent": verification["equivalent"],
    }
    print(json.dumps(output, indent=2))
    return 0 if verification["equivalent"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
