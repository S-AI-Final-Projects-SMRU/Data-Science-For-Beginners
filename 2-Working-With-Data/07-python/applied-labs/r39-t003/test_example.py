"""Unit tests for R39-T003 training-only imputation comparison."""

import unittest

from example import (
    EXPECTED_COMPARISON_TABLE,
    ComparisonCase,
    TrainingOnlyMeanImputer,
    compare_approaches,
    independent_train_only_impute,
)


class TestTrainingOnlyImputationComparison(unittest.TestCase):
    """Verify normal, boundary, failure, and comparison-table behavior."""

    def test_normal_leakage_prevention(self) -> None:
        imputer = TrainingOnlyMeanImputer().fit([2, None, 4])
        self.assertEqual(imputer.fitted_mean_, 3)
        result = imputer.transform([100, None])
        self.assertEqual(result, [100, 3])
        self.assertNotEqual(result, [100, 100])

    def test_direct_matches_independent_and_expected_table(self) -> None:
        report = compare_approaches(EXPECTED_COMPARISON_TABLE)
        self.assertTrue(report["all_passed"])
        self.assertEqual(len(report["cases"]), len(EXPECTED_COMPARISON_TABLE))
        for case_result in report["cases"]:
            self.assertTrue(case_result["matched"], msg=f"Mismatch in {case_result['name']}")

    def test_transform_does_not_refit_on_repeated_calls(self) -> None:
        imputer = TrainingOnlyMeanImputer().fit([2, None, 4])
        first = imputer.transform([100, None])
        second = imputer.transform([500, None, None])
        self.assertEqual(imputer.fitted_mean_, 3)
        self.assertEqual(first, [100, 3])
        self.assertEqual(second, [500, 3, 3])

    def test_boundary_single_observed_and_all_missing_validation(self) -> None:
        imputer = TrainingOnlyMeanImputer().fit([42, None])
        self.assertEqual(imputer.fitted_mean_, 42)
        self.assertEqual(imputer.transform([None, None]), [42, 42])

        ref_mean, ref_val = independent_train_only_impute([42, None], [None, None])
        self.assertEqual(ref_mean, 42)
        self.assertEqual(ref_val, [42, 42])

    def test_all_missing_and_empty_training_rejected(self) -> None:
        for bad_train in ([None], [None, None], []):
            with self.subTest(bad_train=bad_train):
                with self.assertRaises(ValueError):
                    TrainingOnlyMeanImputer().fit(bad_train)
                with self.assertRaises(ValueError):
                    independent_train_only_impute(bad_train, [100, None])

    def test_transform_before_fit_raises(self) -> None:
        imputer = TrainingOnlyMeanImputer()
        with self.assertRaises(RuntimeError):
            imputer.transform([100, None])

    def test_deliberate_wrong_expected_result_fails_comparison(self) -> None:
        wrong_table = (
            ComparisonCase(
                name="deliberate_leaky_expectation",
                train=[2, None, 4],
                validation=[100, None],
                expected_mean=3,
                expected_validation=[100, 100],
            ),
        )
        report = compare_approaches(wrong_table)
        self.assertFalse(report["all_passed"])
        self.assertFalse(report["cases"][0]["matched"])


if __name__ == "__main__":
    unittest.main()
