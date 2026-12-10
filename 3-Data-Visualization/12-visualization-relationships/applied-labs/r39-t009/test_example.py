"""Unit tests for R39-T009 chart-data consistency experiment."""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

import example  # noqa: E402


class TestChartDataConsistency(unittest.TestCase):
    def test_normal_unfiltered_summary(self) -> None:
        summary = example.build_category_summary(example.DEFAULT_ROWS)
        self.assertEqual(summary.labels, ("A", "B", "C"))
        self.assertEqual(summary.counts, {"A": 2, "B": 1, "C": 3})
        self.assertEqual(summary.displayed_total, 6)
        check = example.verify_chart_consistency(summary, example.DEFAULT_ROWS)
        self.assertTrue(check["consistent"])
        self.assertEqual(check["errors"], [])

    def test_normal_filtered_ab_summary(self) -> None:
        summary = example.build_category_summary(example.DEFAULT_ROWS, ("A", "B"))
        self.assertEqual(summary.labels, ("A", "B"))
        self.assertEqual(summary.counts, {"A": 2, "B": 1})
        self.assertEqual(summary.displayed_total, 3)
        check = example.verify_chart_consistency(summary, example.DEFAULT_ROWS)
        self.assertTrue(check["consistent"])

    def test_boundary_empty_inputs_and_no_match_filter(self) -> None:
        empty_summary = example.build_category_summary([])
        self.assertEqual(empty_summary.labels, ())
        self.assertEqual(empty_summary.counts, {})
        self.assertEqual(empty_summary.displayed_total, 0)
        self.assertTrue(example.verify_chart_consistency(empty_summary, [])["consistent"])

        no_match = example.build_category_summary(example.DEFAULT_ROWS, ("Z",))
        self.assertEqual(no_match.labels, ())
        self.assertEqual(no_match.counts, {})
        self.assertEqual(no_match.displayed_total, 0)
        self.assertTrue(
            example.verify_chart_consistency(no_match, example.DEFAULT_ROWS)["consistent"]
        )

    def test_failure_deliberate_wrong_total_detected(self) -> None:
        filtered = example.build_category_summary(example.DEFAULT_ROWS, ("A", "B"))
        stale_total = example.ChartSummary(
            labels=filtered.labels,
            counts=filtered.counts,
            displayed_total=6,
            row_count=filtered.row_count,
            filter_applied=filtered.filter_applied,
        )
        check = example.verify_chart_consistency(stale_total, example.DEFAULT_ROWS)
        self.assertFalse(check["consistent"])
        self.assertTrue(any("displayed_total" in err for err in check["errors"]))

    def test_failure_label_mismatch_detected(self) -> None:
        filtered = example.build_category_summary(example.DEFAULT_ROWS, ("A", "B"))
        mismatched_labels = example.ChartSummary(
            labels=("A", "B", "C"),
            counts=filtered.counts,
            displayed_total=filtered.displayed_total,
            row_count=filtered.row_count,
            filter_applied=filtered.filter_applied,
        )
        check = example.verify_chart_consistency(mismatched_labels, example.DEFAULT_ROWS)
        self.assertFalse(check["consistent"])
        self.assertTrue(any("Label/count key mismatch" in err for err in check["errors"]))

    def test_controlled_comparison_three_configurations(self) -> None:
        comparison = example.run_controlled_comparison()
        self.assertEqual(len(comparison), 3)
        self.assertTrue(all(item["consistent"] for item in comparison))
        self.assertEqual(
            [item["displayed_total"] for item in comparison],
            [6, 3, 300],
        )

    def test_cli_nonzero_exit_on_failure_flag(self) -> None:
        ok_proc = subprocess.run(
            [sys.executable, str(MODULE_DIR / "example.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(ok_proc.returncode, 0)

        fail_proc = subprocess.run(
            [sys.executable, str(MODULE_DIR / "example.py"), "--fail-on-error"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(fail_proc.returncode, 0)


if __name__ == "__main__":
    unittest.main()
