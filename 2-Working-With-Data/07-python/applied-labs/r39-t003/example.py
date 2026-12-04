"""R39-T003: Training-only missing-value mean imputation (compare two approaches).

Demonstrates fit/transform separation for missing-value imputation using only
the Python 3 standard library on small local fixtures:
1. Direct implementation: stateful ``TrainingOnlyMeanImputer`` with ``fit`` and
   ``transform`` methods.
2. Independent reference calculation + explicit expected-result table over the
   exact same inputs.
"""

from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from dataclasses import dataclass
from typing import Any, Sequence

Number = int | float
OptionalNumber = Number | None


def _is_missing(value: Any) -> bool:
    """Return True for None or float NaN."""
    return value is None or (isinstance(value, float) and math.isnan(value))


def _normalize_number(value: float) -> Number:
    """Return int when a float represents an exact whole number."""
    return int(value) if value.is_integer() else value


def _validate_observations(values: Sequence[OptionalNumber], split_name: str) -> list[OptionalNumber]:
    """Validate that observations are a sequence of numbers or None."""
    validated: list[OptionalNumber] = []
    for item in values:
        if item is None:
            validated.append(None)
            continue
        if isinstance(item, bool) or not isinstance(item, (int, float)):
            raise TypeError(f"{split_name} contains unsupported value: {item!r}")
        if isinstance(item, float) and math.isinf(item):
            raise ValueError(f"{split_name} contains non-finite value: {item!r}")
        if isinstance(item, float) and math.isnan(item):
            validated.append(None)
        else:
            validated.append(item)
    return validated


class TrainingOnlyMeanImputer:
    """Direct stateful imputer that fits on training data only."""

    def __init__(self) -> None:
        self.fitted_mean_: Number | None = None
        self.observed_count_: int = 0

    def fit(self, train_values: Sequence[OptionalNumber]) -> "TrainingOnlyMeanImputer":
        """Compute and store the mean of non-missing training observations."""
        cleaned = _validate_observations(train_values, "train")
        observed = [float(x) for x in cleaned if not _is_missing(x)]
        if not observed:
            raise ValueError("Cannot fit imputer: training input has no non-missing values.")
        mean_val = math.fsum(observed) / len(observed)
        self.fitted_mean_ = _normalize_number(mean_val)
        self.observed_count_ = len(observed)
        return self

    def transform(self, values: Sequence[OptionalNumber]) -> list[Number]:
        """Impute missing values using the stored training mean without refitting."""
        if self.fitted_mean_ is None:
            raise RuntimeError("Imputer must be fitted on training data before calling transform().")
        cleaned = _validate_observations(values, "validation")
        return [self.fitted_mean_ if _is_missing(x) else x for x in cleaned]  # type: ignore[misc]

    def fit_transform(self, train_values: Sequence[OptionalNumber]) -> list[Number]:
        """Fit on training values and return imputed training values."""
        return self.fit(train_values).transform(train_values)


def independent_train_only_impute(
    train_values: Sequence[OptionalNumber],
    validation_values: Sequence[OptionalNumber],
) -> tuple[Number, list[Number]]:
    """Simpler independent calculation using statistics.mean on training data."""
    cleaned_train = _validate_observations(train_values, "train")
    cleaned_val = _validate_observations(validation_values, "validation")
    observed_train = [x for x in cleaned_train if x is not None]
    if not observed_train:
        raise ValueError("Cannot compute training mean from all-missing or empty input.")
    ref_mean = _normalize_number(float(statistics.mean(observed_train)))
    imputed_val = [ref_mean if x is None else x for x in cleaned_val]
    return ref_mean, imputed_val


@dataclass(frozen=True)
class ComparisonCase:
    """Identical input fixture and explicit expected result for both approaches."""

    name: str
    train: list[OptionalNumber]
    validation: list[OptionalNumber]
    expected_mean: Number | None
    expected_validation: list[Number] | None
    expect_error: bool = False


EXPECTED_COMPARISON_TABLE: tuple[ComparisonCase, ...] = (
    ComparisonCase(
        name="normal_leakage_check",
        train=[2, None, 4],
        validation=[100, None],
        expected_mean=3,
        expected_validation=[100, 3],
    ),
    ComparisonCase(
        name="boundary_single_observed_train",
        train=[5],
        validation=[None],
        expected_mean=5,
        expected_validation=[5],
    ),
    ComparisonCase(
        name="boundary_all_missing_validation",
        train=[42, None],
        validation=[None, None],
        expected_mean=42,
        expected_validation=[42, 42],
    ),
    ComparisonCase(
        name="fractional_mean_case",
        train=[1, 2, None],
        validation=[None, 10],
        expected_mean=1.5,
        expected_validation=[1.5, 10],
    ),
    ComparisonCase(
        name="failure_all_missing_train",
        train=[None, None],
        validation=[100, None],
        expected_mean=None,
        expected_validation=None,
        expect_error=True,
    ),
    ComparisonCase(
        name="failure_empty_train",
        train=[],
        validation=[None],
        expected_mean=None,
        expected_validation=None,
        expect_error=True,
    ),
)


def compare_approaches(
    cases: Sequence[ComparisonCase] = EXPECTED_COMPARISON_TABLE,
) -> dict[str, Any]:
    """Run direct imputer and independent calculation on identical inputs."""
    results: list[dict[str, Any]] = []
    all_matched = True

    for case in cases:
        if case.expect_error:
            direct_error: str | None = None
            ref_error: str | None = None
            try:
                TrainingOnlyMeanImputer().fit(case.train)
            except ValueError as exc:
                direct_error = type(exc).__name__
            try:
                independent_train_only_impute(case.train, case.validation)
            except ValueError as exc:
                ref_error = type(exc).__name__

            matched = direct_error == "ValueError" and ref_error == "ValueError"
            all_matched = all_matched and matched
            results.append(
                {
                    "name": case.name,
                    "train": case.train,
                    "validation": case.validation,
                    "expected": {"rejected": True, "error_type": "ValueError"},
                    "direct": {"rejected": direct_error is not None, "error_type": direct_error},
                    "independent": {"rejected": ref_error is not None, "error_type": ref_error},
                    "matched": matched,
                }
            )
            continue

        imputer = TrainingOnlyMeanImputer().fit(case.train)
        direct_mean = imputer.fitted_mean_
        direct_val = imputer.transform(case.validation)

        ref_mean, ref_val = independent_train_only_impute(case.train, case.validation)

        matched = (
            direct_mean == case.expected_mean
            and direct_val == case.expected_validation
            and ref_mean == case.expected_mean
            and ref_val == case.expected_validation
            and direct_mean == ref_mean
            and direct_val == ref_val
        )
        all_matched = all_matched and matched
        results.append(
            {
                "name": case.name,
                "train": case.train,
                "validation": case.validation,
                "expected": {
                    "fitted_mean": case.expected_mean,
                    "imputed_validation": case.expected_validation,
                },
                "direct": {
                    "fitted_mean": direct_mean,
                    "imputed_validation": direct_val,
                },
                "independent": {
                    "fitted_mean": ref_mean,
                    "imputed_validation": ref_val,
                },
                "matched": matched,
            }
        )

    return {
        "task": "R39-T003",
        "simulation_notice": "Local Python standard-library fixture only; no pandas, sklearn, GPU, or cloud service.",
        "all_passed": all_matched,
        "cases": results,
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Compare training-only mean imputation against an independent calculation."
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify all cases match and exit non-zero on any discrepancy.",
    )
    args = parser.parse_args(argv)

    report = compare_approaches()
    print(json.dumps(report, indent=2))
    if args.check and not report["all_passed"]:
        return 1
    return 0 if report["all_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
