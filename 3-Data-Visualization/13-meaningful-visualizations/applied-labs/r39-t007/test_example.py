"""Regression tests for R39-T007 chart-data consistency worked example."""

from __future__ import annotations

import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

import example  # noqa: E402


class ChartDataConsistencyTests(unittest.TestCase):
    """Tests covering normal, boundary, and failure consistency scenarios."""

    def test_unfiltered_worked_example_counts_and_total(self) -> None:
        summary = example.build_category_summary(["A", "A", "B", "C", "C", "C"])
        self.assertEqual(summary["labels"], ["A", "B", "C"])
        self.assertEqual(summary["counts"], {"A": 2, "B": 1, "C": 3})
        self.assertEqual(summary["values"], [2, 1, 3])
        self.assertEqual(summary["total"], 6)

        check = example.verify_chart_data_consistency(summary)
        self.assertTrue(check["consistent"])
        self.assertEqual(check["errors"], [])

    def test_filtered_ab_worked_example_counts_and_total(self) -> None:
        summary = example.build_category_summary(
            ["A", "A", "B", "C", "C", "C"],
            allowed_categories=["A", "B"],
        )
        self.assertEqual(summary["labels"], ["A", "B"])
        self.assertEqual(summary["counts"], {"A": 2, "B": 1})
        self.assertEqual(summary["values"], [2, 1])
        self.assertEqual(summary["total"], 3)
        self.assertEqual(summary["source_row_count"], 6)
        self.assertEqual(summary["included_row_count"], 3)

        check = example.verify_chart_data_consistency(summary)
        self.assertTrue(check["consistent"])
        self.assertEqual(check["errors"], [])

    def test_empty_rows_boundary(self) -> None:
        summary = example.build_category_summary([])
        self.assertEqual(summary["labels"], [])
        self.assertEqual(summary["counts"], {})
        self.assertEqual(summary["values"], [])
        self.assertEqual(summary["total"], 0)

        check = example.verify_chart_data_consistency(summary)
        self.assertTrue(check["consistent"])

    def test_filter_with_no_matching_categories_boundary(self) -> None:
        summary = example.build_category_summary(["A", "A", "B"], allowed_categories=["Z"])
        self.assertEqual(summary["labels"], [])
        self.assertEqual(summary["counts"], {})
        self.assertEqual(summary["total"], 0)

        check = example.verify_chart_data_consistency(summary)
        self.assertTrue(check["consistent"])

    def test_whitespace_normalization_and_empty_row_rejection(self) -> None:
        summary = example.build_category_summary([" A ", "A", " B "])
        self.assertEqual(summary["counts"], {"A": 2, "B": 1})
        self.assertEqual(summary["total"], 3)

        with self.assertRaises(ValueError):
            example.build_category_summary(["A", "   ", "B"])

    def test_stale_unfiltered_total_fails_consistency(self) -> None:
        filtered = example.build_category_summary(
            ["A", "A", "B", "C", "C", "C"],
            allowed_categories=["A", "B"],
        )
        check = example.verify_chart_data_consistency(
            filtered,
            displayed_labels=["A", "B"],
            displayed_counts=[2, 1],
            displayed_total=6,
        )
        self.assertFalse(check["consistent"])
        self.assertGreaterEqual(len(check["errors"]), 1)

    def test_misaligned_labels_fail_consistency(self) -> None:
        unfiltered = example.build_category_summary(["A", "A", "B", "C", "C", "C"])
        check = example.verify_chart_data_consistency(
            unfiltered,
            displayed_labels=["C", "B", "A"],
            displayed_counts=[2, 1, 3],
            displayed_total=6,
        )
        self.assertFalse(check["consistent"])
        self.assertTrue(any("labels" in err.lower() for err in check["errors"]))

    def test_deliberate_wrong_result_raises_assertion_error(self) -> None:
        filtered = example.build_category_summary(
            ["A", "A", "B", "C", "C", "C"],
            allowed_categories=["A", "B"],
        )
        with self.assertRaises(AssertionError):
            self.assertEqual(filtered["total"], 6)

    def test_cli_main_outputs_expected_worked_example(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            exit_code = example.main()
        self.assertEqual(exit_code, 0)
        payload = json.loads(buf.getvalue())
        self.assertEqual(payload["task"], "R39-T007")
        self.assertTrue(payload["simulation"])
        self.assertEqual(payload["unfiltered"]["counts"], {"A": 2, "B": 1, "C": 3})
        self.assertEqual(payload["unfiltered"]["total"], 6)
        self.assertEqual(payload["filtered_ab"]["counts"], {"A": 2, "B": 1})
        self.assertEqual(payload["filtered_ab"]["total"], 3)


if __name__ == "__main__":
    unittest.main()
