"""R39-T009: Chart-data consistency evaluation experiment.

Builds a local category summary from small in-memory fixtures and verifies
that chart labels, per-category counts, and the displayed total all refer to
the same underlying (optionally filtered) rows.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from dataclasses import dataclass
from typing import Iterable, Sequence

DEFAULT_ROWS: tuple[str, ...] = ("A", "A", "B", "C", "C", "C")
DEFAULT_FILTER: tuple[str, ...] = ("A", "B")


@dataclass(frozen=True)
class ChartSummary:
    """Structured chart-data payload derived from a sequence of category rows."""

    labels: tuple[str, ...]
    counts: dict[str, int]
    displayed_total: int
    row_count: int
    filter_applied: tuple[str, ...] | None

    def to_dict(self) -> dict[str, object]:
        return {
            "labels": list(self.labels),
            "counts": dict(self.counts),
            "displayed_total": self.displayed_total,
            "row_count": self.row_count,
            "filter_applied": (
                list(self.filter_applied) if self.filter_applied is not None else None
            ),
        }


def build_category_summary(
    rows: Sequence[str],
    allowed_categories: Iterable[str] | None = None,
) -> ChartSummary:
    """Group rows by category label and compute counts and total from the same data."""
    if allowed_categories is not None:
        allowed_set = set(allowed_categories)
        filter_tuple: tuple[str, ...] | None = tuple(sorted(allowed_set))
        active_rows = [row for row in rows if row in allowed_set]
    else:
        filter_tuple = None
        active_rows = list(rows)

    counts: dict[str, int] = {}
    for row in active_rows:
        counts[row] = counts.get(row, 0) + 1

    labels = tuple(sorted(counts.keys()))
    ordered_counts = {label: counts[label] for label in labels}
    displayed_total = len(active_rows)

    return ChartSummary(
        labels=labels,
        counts=ordered_counts,
        displayed_total=displayed_total,
        row_count=len(active_rows),
        filter_applied=filter_tuple,
    )


def verify_chart_consistency(
    summary: ChartSummary,
    source_rows: Sequence[str],
) -> dict[str, object]:
    """Verify that labels, counts, and displayed_total agree with source_rows."""
    expected = build_category_summary(source_rows, summary.filter_applied)
    errors: list[str] = []

    if tuple(summary.labels) != tuple(summary.counts.keys()):
        errors.append(
            f"Label/count key mismatch: labels={list(summary.labels)} vs counts={list(summary.counts.keys())}"
        )

    counts_sum = sum(summary.counts.values())
    if counts_sum != summary.displayed_total:
        errors.append(
            f"Counts sum ({counts_sum}) does not equal displayed_total ({summary.displayed_total})"
        )

    if summary.displayed_total != expected.displayed_total:
        errors.append(
            f"Displayed total ({summary.displayed_total}) does not match expected total ({expected.displayed_total})"
        )

    if summary.counts != expected.counts:
        errors.append(
            f"Counts ({summary.counts}) do not match expected counts ({expected.counts})"
        )

    return {
        "consistent": len(errors) == 0,
        "errors": errors,
        "expected": expected.to_dict(),
        "actual": summary.to_dict(),
    }


def run_controlled_comparison() -> list[dict[str, object]]:
    """Compare three small controlled input sizes/configurations on consistency and work."""
    configs = [
        {
            "name": "config_1_small_unfiltered_n6",
            "rows": list(DEFAULT_ROWS),
            "filter": None,
        },
        {
            "name": "config_2_small_filtered_ab_n6",
            "rows": list(DEFAULT_ROWS),
            "filter": list(DEFAULT_FILTER),
        },
        {
            "name": "config_3_scaled_filtered_ab_n600",
            "rows": list(DEFAULT_ROWS) * 100,
            "filter": list(DEFAULT_FILTER),
        },
    ]

    results: list[dict[str, object]] = []
    for cfg in configs:
        rows: list[str] = cfg["rows"]  # type: ignore[assignment]
        flt: list[str] | None = cfg["filter"]  # type: ignore[assignment]
        start = time.perf_counter()
        summary = build_category_summary(rows, flt)
        check = verify_chart_consistency(summary, rows)
        elapsed_ms = round((time.perf_counter() - start) * 1000.0, 4)

        results.append(
            {
                "config": cfg["name"],
                "input_rows": len(rows),
                "filtered_rows": summary.row_count,
                "distinct_labels": len(summary.labels),
                "counts": summary.counts,
                "displayed_total": summary.displayed_total,
                "consistent": check["consistent"],
                "elapsed_ms": elapsed_ms,
            }
        )
    return results


def build_report(include_deliberate_failure: bool = False) -> dict[str, object]:
    """Build the full R39-T009 experiment report."""
    unfiltered = build_category_summary(DEFAULT_ROWS)
    filtered_ab = build_category_summary(DEFAULT_ROWS, DEFAULT_FILTER)
    empty_boundary = build_category_summary(DEFAULT_ROWS, ("Z",))

    unfiltered_check = verify_chart_consistency(unfiltered, DEFAULT_ROWS)
    filtered_check = verify_chart_consistency(filtered_ab, DEFAULT_ROWS)
    boundary_check = verify_chart_consistency(empty_boundary, DEFAULT_ROWS)

    # Deliberate wrong result: stale total (6 instead of 3) after filtering to A/B.
    corrupted_summary = ChartSummary(
        labels=filtered_ab.labels,
        counts=filtered_ab.counts,
        displayed_total=6,
        row_count=filtered_ab.row_count,
        filter_applied=filtered_ab.filter_applied,
    )
    failure_check = verify_chart_consistency(corrupted_summary, DEFAULT_ROWS)

    comparison = run_controlled_comparison()

    overall_ok = (
        bool(unfiltered_check["consistent"])
        and bool(filtered_check["consistent"])
        and bool(boundary_check["consistent"])
        and (not bool(failure_check["consistent"]) if not include_deliberate_failure else False)
    )

    return {
        "task": "R39-T009",
        "simulation_note": "Local Python standard-library fixtures only; no external dataset, GPU, or trained model.",
        "normal_unfiltered": {
            "summary": unfiltered.to_dict(),
            "consistent": unfiltered_check["consistent"],
        },
        "normal_filtered_ab": {
            "summary": filtered_ab.to_dict(),
            "consistent": filtered_check["consistent"],
        },
        "boundary_empty_filter": {
            "summary": empty_boundary.to_dict(),
            "consistent": boundary_check["consistent"],
        },
        "deliberate_failure_detection": {
            "injected_fault": "stale_displayed_total_6_for_filtered_ab",
            "consistent": failure_check["consistent"],
            "errors": failure_check["errors"],
        },
        "controlled_comparison": comparison,
        "trade_off_summary": (
            "Filtering before aggregation lowers distinct chart labels (3 -> 2) and displayed total (6 -> 3), "
            "while row-scan work scales linearly with input size (6 -> 600 rows) and summary map size stays bounded by label count."
        ),
        "overall_ok": overall_ok,
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="R39-T009: Local chart-data consistency evaluation experiment."
    )
    parser.add_argument(
        "--fail-on-error",
        action="store_true",
        help="Exit with code 1 when evaluating the deliberate wrong result.",
    )
    args = parser.parse_args(argv)

    report = build_report(include_deliberate_failure=args.fail_on_error)
    print(json.dumps(report, indent=2))
    return 0 if report["overall_ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
