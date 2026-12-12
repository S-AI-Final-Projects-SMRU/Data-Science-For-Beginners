"""Local chart-data consistency worked example for R39-T007.

Extends 3-Data-Visualization/13-meaningful-visualizations by grouping raw
category rows, computing filtered and unfiltered totals, and verifying that
chart labels, counts, and displayed totals all refer to the same underlying
data. Uses Python 3 standard library only with small local fixtures.
"""

from __future__ import annotations

import json
from collections import Counter
from typing import Any, Iterable, Sequence

DEFAULT_ROWS: tuple[str, ...] = ("A", "A", "B", "C", "C", "C")
DEFAULT_FILTER_CATEGORIES: tuple[str, ...] = ("A", "B")


def normalize_rows(rows: Iterable[str]) -> list[str]:
    """Validate and normalize category labels from an iterable of rows."""
    normalized: list[str] = []
    for index, item in enumerate(rows):
        if not isinstance(item, str):
            raise ValueError(f"Row at index {index} must be a string, got {type(item).__name__}.")
        cleaned = item.strip()
        if not cleaned:
            raise ValueError(f"Row at index {index} must not be empty or whitespace.")
        normalized.append(cleaned)
    return normalized


def build_category_summary(
    rows: Iterable[str],
    allowed_categories: Iterable[str] | None = None,
) -> dict[str, Any]:
    """Group category rows into sorted labels, counts, and an aggregate total."""
    normalized_rows = normalize_rows(rows)
    filter_list: list[str] | None = None

    if allowed_categories is not None:
        filter_list = normalize_rows(allowed_categories)
        allowed_set = set(filter_list)
        included_rows = [row for row in normalized_rows if row in allowed_set]
    else:
        included_rows = list(normalized_rows)

    counter = Counter(included_rows)
    labels = sorted(counter.keys())
    counts = {label: counter[label] for label in labels}
    values = [counts[label] for label in labels]
    total = sum(values)

    return {
        "labels": labels,
        "counts": counts,
        "values": values,
        "total": total,
        "filtered_categories": filter_list,
        "source_row_count": len(normalized_rows),
        "included_row_count": len(included_rows),
    }


def verify_chart_data_consistency(
    summary: dict[str, Any],
    displayed_labels: Sequence[str] | None = None,
    displayed_counts: Sequence[int] | None = None,
    displayed_total: int | None = None,
) -> dict[str, Any]:
    """Verify that displayed chart labels, counts, and total match the summary."""
    labels_to_check = list(summary["labels"] if displayed_labels is None else displayed_labels)
    counts_to_check = list(summary["values"] if displayed_counts is None else displayed_counts)
    total_to_check = summary["total"] if displayed_total is None else displayed_total

    errors: list[str] = []

    if len(labels_to_check) != len(counts_to_check):
        errors.append(
            f"Label/count length mismatch: {len(labels_to_check)} labels vs {len(counts_to_check)} counts."
        )
    if labels_to_check != summary["labels"]:
        errors.append(
            f"Displayed labels {labels_to_check} do not match summary labels {summary['labels']}."
        )
    if counts_to_check != summary["values"]:
        errors.append(
            f"Displayed counts {counts_to_check} do not match summary counts {summary['values']}."
        )
    if sum(counts_to_check) != total_to_check:
        errors.append(
            f"Displayed total {total_to_check} does not equal sum of displayed counts {sum(counts_to_check)}."
        )
    if total_to_check != summary["total"]:
        errors.append(
            f"Displayed total {total_to_check} does not match summary total {summary['total']}."
        )

    return {
        "consistent": len(errors) == 0,
        "errors": errors,
        "displayed_labels": labels_to_check,
        "displayed_counts": counts_to_check,
        "displayed_total": total_to_check,
        "expected_total": summary["total"],
    }


def run_worked_example(
    rows: Iterable[str] = DEFAULT_ROWS,
    filter_categories: Iterable[str] = DEFAULT_FILTER_CATEGORIES,
) -> dict[str, Any]:
    """Run the worked example for both unfiltered and A/B filtered views."""
    row_list = list(rows)
    unfiltered = build_category_summary(row_list)
    unfiltered_check = verify_chart_data_consistency(unfiltered)

    filtered_ab = build_category_summary(row_list, allowed_categories=filter_categories)
    filtered_ab_check = verify_chart_data_consistency(filtered_ab)

    return {
        "task": "R39-T007",
        "lesson": "3-Data-Visualization/13-meaningful-visualizations",
        "simulation": True,
        "input_rows": row_list,
        "unfiltered": unfiltered,
        "unfiltered_consistency": unfiltered_check,
        "filtered_ab": filtered_ab,
        "filtered_ab_consistency": filtered_ab_check,
    }


def main() -> int:
    """Print the deterministic worked-example JSON report and exit 0 if consistent."""
    report = run_worked_example()
    print(json.dumps(report, indent=2))
    all_ok = (
        report["unfiltered_consistency"]["consistent"]
        and report["filtered_ab_consistency"]["consistent"]
    )
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
