"""Unit tests for R39-T002 training-only imputation boundary-case fixture."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from example import TrainingOnlyMeanImputer, run_fixture_report


class TrainingOnlyImputationTests(unittest.TestCase):
    def test_training_only_fit_prevents_validation_leakage(self) -> None:
        imputer = TrainingOnlyMeanImputer().fit([2, None, 4])
        self.assertEqual(imputer.mean_, 3)

        validation_out = imputer.transform([100, None])
        self.assertEqual(validation_out, [100, 3])
        self.assertNotEqual(validation_out, [100, 100])

    def test_smallest_valid_training_input_single_observed_value(self) -> None:
        imputer = TrainingOnlyMeanImputer().fit([5])
        self.assertEqual(imputer.observed_count_, 1)
        self.assertEqual(imputer.mean_, 5)
        self.assertEqual(imputer.transform([None]), [5])

    def test_boundary_one_observed_one_missing_and_all_missing_validation(self) -> None:
        imputer = TrainingOnlyMeanImputer().fit([42, None])
        self.assertEqual(imputer.observed_count_, 1)
        self.assertEqual(imputer.mean_, 42)
        self.assertEqual(imputer.transform([None, None]), [42, 42])

    def test_all_missing_training_input_is_rejected(self) -> None:
        for invalid_train in ([None], [None, None], []):
            with self.subTest(invalid_train=invalid_train):
                with self.assertRaises(ValueError):
                    TrainingOnlyMeanImputer().fit(invalid_train)

    def test_transform_before_fit_is_rejected(self) -> None:
        imputer = TrainingOnlyMeanImputer()
        with self.assertRaises(RuntimeError):
            imputer.transform([1, None])

    def test_non_numeric_observation_is_rejected(self) -> None:
        with self.assertRaises(TypeError):
            TrainingOnlyMeanImputer().fit(["bad", 2])  # type: ignore[list-item]
        with self.assertRaises(TypeError):
            TrainingOnlyMeanImputer().fit([True, 2])  # type: ignore[list-item]

    def test_fresh_process_cli_reports_expected_output_and_nonzero_on_failure(self) -> None:
        script_path = MODULE_DIR / "example.py"
        completed = subprocess.run(
            [sys.executable, str(script_path), "--check"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(completed.returncode, 0, msg=completed.stderr)
        payload = json.loads(completed.stdout)
        self.assertTrue(payload["all_passed"])
        self.assertEqual(
            payload["scenarios"]["normal_leakage_check"]["imputed_validation"],
            [100, 3],
        )

        # Verify that a deliberate wrong expectation fails in a fresh process.
        bad_check = subprocess.run(
            [
                sys.executable,
                "-c",
                (
                    "import sys; sys.path.insert(0, str(sys.argv[1])); "
                    "from example import TrainingOnlyMeanImputer; "
                    "out = TrainingOnlyMeanImputer().fit([2, None, 4]).transform([100, None]); "
                    "assert out == [100, 100], f'Expected failure, got {out}'"
                ),
                str(MODULE_DIR),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(bad_check.returncode, 0)

    def test_report_all_passed(self) -> None:
        report = run_fixture_report()
        self.assertTrue(report["all_passed"])


if __name__ == "__main__":
    unittest.main()
