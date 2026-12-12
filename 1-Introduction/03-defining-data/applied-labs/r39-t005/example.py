"""R39-T005: Security-Scenario Rubric — Offline Service Adapter.

Extends "1-Introduction/03-defining-data/README.md" with three fictional
security scenarios encoded with ``asset``, ``threat``, ``control``, and
``residual-risk`` fields, evaluated by a structural rubric checker.

The external threat-control alignment dependency (which could be a remote
policy service or LLM-based grader in a real deployment) is placed behind a
callable interface (``ThreatControlEvaluator``) and backed by a deterministic
local adapter (``deterministic_local_adapter``).

Simulation notice:
    All scenarios and evaluations are local, deterministic fixtures using only
    the Python 3 standard library. No model download, paid provider, GPU, or
    external network service is used.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Callable, Mapping, Sequence

REQUIRED_FIELDS: tuple[str, ...] = (
    "asset",
    "threat",
    "control",
    "residual-risk",
)

# Real-service behaviors that the deterministic local adapter does NOT establish.
UNVERIFIED_REAL_SERVICE_BEHAVIORS: tuple[str, ...] = (
    "Semantic judgment of explanation quality or subtle control gaps by a human reviewer or live LLM service.",
    "Live remote API transport behavior including TLS, authentication, rate limits, timeouts, retries, or payload schema drift.",
    "Actual runtime enforcement of database permissions, sensor hardware integrity, or API transport security in production.",
)

# Deterministic domain-keyword table for the local adapter.
# Each domain maps threat keywords to control keywords that address that threat.
_DOMAIN_RULES: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "database_access": (
        ("sql", "query", "injection", "database", "schema", "phone", "bank"),
        ("parameterized", "least-privilege", "role", "validation", "access"),
    ),
    "log_integrity": (
        ("log", "sensor", "tampered", "corrupted", "error", "token"),
        ("checksum", "cryptographic", "validate", "quarantine", "sign"),
    ),
    "api_transport": (
        ("api", "scraping", "mitm", "man-in-the-middle", "interception", "unauthenticated"),
        ("tls", "https", "oauth", "token", "authentication", "rate-limit", "encrypt"),
    ),
}

ThreatControlEvaluator = Callable[[str, str], dict[str, Any]]


@dataclass(frozen=True)
class Scenario:
    """A fictional security scenario tied to 1-Introduction/03-defining-data."""

    scenario_id: str
    lesson_section: str
    asset: str
    threat: str
    control: str
    residual_risk: str

    def to_dict(self) -> dict[str, str]:
        """Serialize scenario fields using the rubric's field names."""
        return {
            "scenario_id": self.scenario_id,
            "lesson_section": self.lesson_section,
            "asset": self.asset,
            "threat": self.threat,
            "control": self.control,
            "residual-risk": self.residual_risk,
        }


def build_default_scenarios() -> list[Scenario]:
    """Return the three fictional scenarios tied to Defining Data."""
    return [
        Scenario(
            scenario_id="S1-structured-customer-db-pass",
            lesson_section="Structured Data & Sources of Data (Databases)",
            asset=(
                "Structured customer relational database table containing validated "
                "phone numbers and bank statement records"
            ),
            threat=(
                "Unauthorized SQL query or schema-bypass injection exposing customer "
                "phone numbers and financial rows"
            ),
            control=(
                "Enforce parameterized database queries, column-level validation rules, "
                "and least-privilege database role access"
            ),
            residual_risk=(
                "Authorized analysts with legitimate query access could still export "
                "aggregated records without DLP monitoring"
            ),
        ),
        Scenario(
            scenario_id="S2-missing-asset-fail",
            lesson_section="Unstructured Data (Sensor Logs)",
            asset="",
            threat=(
                "Corrupted or tampered unstructured sensor log entries injecting false "
                "'e' error tokens"
            ),
            control=(
                "Validate incoming sensor log streams with cryptographic checksums and "
                "quarantine malformed entries"
            ),
            residual_risk=(
                "Upstream sensor hardware faults before log signing can still emit "
                "inaccurate readings"
            ),
        ),
        Scenario(
            scenario_id="S3-unrelated-control-review",
            lesson_section="Semi-structured Data & Sources of Data (APIs / JSON)",
            asset=(
                "Semi-structured JSON smartwatch heart-rate feed ingested from an "
                "external health API"
            ),
            threat=(
                "Unauthenticated API scraping and man-in-the-middle interception of "
                "JSON heart-rate payloads"
            ),
            control=(
                "Convert JSON files to qualitative categorical labels for monthly "
                "spreadsheet reporting"
            ),
            residual_risk=(
                "External API transport and authentication remain unprotected during "
                "ingestion"
            ),
        ),
    ]


def deterministic_local_adapter(threat: str, control: str) -> dict[str, Any]:
    """Deterministic offline adapter implementing ThreatControlEvaluator.

    Checks whether the control text shares a security domain with the threat
    text using a fixed keyword table. This is a local simulation only; see
    ``UNVERIFIED_REAL_SERVICE_BEHAVIORS`` for what it does not establish.
    """
    threat_lower = threat.lower()
    control_lower = control.lower()

    for domain, (threat_kws, control_kws) in _DOMAIN_RULES.items():
        matched_threat = [kw for kw in threat_kws if kw in threat_lower]
        if not matched_threat:
            continue
        matched_control = [kw for kw in control_kws if kw in control_lower]
        if matched_control:
            return {
                "aligned": True,
                "matched_domain": domain,
                "matched_threat_keywords": matched_threat,
                "matched_control_keywords": matched_control,
                "reason": (
                    f"Simulated adapter matched threat domain '{domain}' "
                    f"with control keywords {matched_control}."
                ),
                "adapter": "deterministic_local_adapter",
                "simulation": True,
            }
        return {
            "aligned": False,
            "matched_domain": domain,
            "matched_threat_keywords": matched_threat,
            "matched_control_keywords": [],
            "reason": (
                f"Control does not address matched threat domain '{domain}' "
                f"(threat keywords: {matched_threat})."
            ),
            "adapter": "deterministic_local_adapter",
            "simulation": True,
        }

    return {
        "aligned": False,
        "matched_domain": None,
        "matched_threat_keywords": [],
        "matched_control_keywords": [],
        "reason": "No known threat domain matched in deterministic local adapter.",
        "adapter": "deterministic_local_adapter",
        "simulation": True,
    }


def _extract_fields(scenario: Scenario | Mapping[str, Any]) -> dict[str, str]:
    """Normalize a Scenario or mapping into canonical rubric fields."""
    if isinstance(scenario, Scenario):
        raw = scenario.to_dict()
    else:
        raw = dict(scenario)

    residual = raw.get("residual-risk")
    if residual is None:
        residual = raw.get("residual_risk", "")

    return {
        "scenario_id": str(raw.get("scenario_id", "unnamed-scenario")).strip(),
        "lesson_section": str(raw.get("lesson_section", "")).strip(),
        "asset": str(raw.get("asset", "")).strip(),
        "threat": str(raw.get("threat", "")).strip(),
        "control": str(raw.get("control", "")).strip(),
        "residual-risk": str(residual or "").strip(),
    }


def evaluate_scenario(
    scenario: Scenario | Mapping[str, Any],
    evaluator: ThreatControlEvaluator = deterministic_local_adapter,
) -> dict[str, Any]:
    """Evaluate a single scenario against the structural security rubric.

    Verdicts:
        - ``FAIL``: one or more required fields (``asset``, ``threat``,
          ``control``, ``residual-risk``) are missing or empty.
        - ``REVIEW``: all fields are present, but ``evaluator(threat, control)``
          reports the control is unrelated to the named threat.
        - ``PASS``: all fields are present and ``evaluator`` reports alignment.
          Human review is still required to judge explanation quality.
    """
    fields = _extract_fields(scenario)
    missing_fields = [name for name in REQUIRED_FIELDS if not fields[name]]

    if missing_fields:
        return {
            "scenario_id": fields["scenario_id"],
            "lesson_section": fields["lesson_section"],
            "verdict": "FAIL",
            "missing_fields": missing_fields,
            "alignment": None,
            "human_review_required": True,
            "human_review_note": (
                "Structural check failed due to missing required field(s): "
                + ", ".join(missing_fields)
            ),
            "simulation": True,
        }

    alignment = evaluator(fields["threat"], fields["control"])
    if not isinstance(alignment, Mapping) or "aligned" not in alignment:
        raise ValueError(
            "ThreatControlEvaluator must return a mapping containing boolean 'aligned'."
        )

    aligned = bool(alignment["aligned"])
    verdict = "PASS" if aligned else "REVIEW"
    note = (
        "Structural rubric passed; human review still judges explanation quality."
        if aligned
        else "Control appears unrelated to the named threat; flagged for human review."
    )

    return {
        "scenario_id": fields["scenario_id"],
        "lesson_section": fields["lesson_section"],
        "verdict": verdict,
        "missing_fields": [],
        "alignment": dict(alignment),
        "human_review_required": True,
        "human_review_note": note,
        "simulation": bool(alignment.get("simulation", True)),
    }


def evaluate_scenarios(
    scenarios: Sequence[Scenario | Mapping[str, Any]] | None = None,
    evaluator: ThreatControlEvaluator = deterministic_local_adapter,
) -> dict[str, Any]:
    """Evaluate a sequence of scenarios and return a summary report."""
    items = list(scenarios) if scenarios is not None else build_default_scenarios()
    results = [evaluate_scenario(item, evaluator=evaluator) for item in items]

    pass_count = sum(1 for r in results if r["verdict"] == "PASS")
    fail_count = sum(1 for r in results if r["verdict"] == "FAIL")
    review_count = sum(1 for r in results if r["verdict"] == "REVIEW")

    return {
        "task": "R39-T005",
        "lesson": "1-Introduction/03-defining-data",
        "simulation": True,
        "total": len(results),
        "pass_count": pass_count,
        "fail_count": fail_count,
        "review_count": review_count,
        "unverified_real_service_behaviors": list(UNVERIFIED_REAL_SERVICE_BEHAVIORS),
        "results": results,
    }


def main() -> int:
    """CLI entrypoint printing the simulated rubric evaluation report as JSON."""
    report = evaluate_scenarios()
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
