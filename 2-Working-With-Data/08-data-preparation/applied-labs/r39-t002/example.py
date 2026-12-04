"""R39-T002: Training-only mean imputation (local boundary-case fixture).

Illustrates fit/transform separation for missing-value imputation without
data leakage:
- ``fit(train_values)`` computes and stores the arithmetic mean from observed
  (non-missing) training values only.
- ``transform(values)`` replaces missing values (``None``) using the stored
  training mean without refitting on validation/test observations.

Boundary decision:
- Valid training input requires at least 1 observed numeric value
  (``observed_count >= 1``).
- ``observed_count == 1`` (e.g. ``[5]`` or ``[42, None]``) is the smallest
  valid training input and yields that single observed value as the mean.
- ``observed_count == 0`` (e.g. ``[]``, ``[None]``, ``[None, None]``) is
  rejected with ``ValueError`` because a mean cannot be computed from zero
  observations and defaulting to ``0`` would fabricate data.
- Validation input with all missing values (e.g. ``[None]``) IS valid during
  ``transform`` because ``transform`` never refits on validation observations.

This is a local, standard-library-only simulation using small in-memory lists
(no pandas/scikit-learn dependency, model download, GPU, or cloud service).
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import dataclass
from typing import Iterable, List, Optional, Sequence, Union

Number = Union[int, float]
Observation = Optional[Number]


def _is_missing(value: object) -> bool:
    """Return True if value represents a missing observation (None or NaN)."""
    if value is None:
        return True
    if isinstance(value, float) and math.isnan(value):
        return True
    return False


def _validate_observed_number(value: object) -> float:
    """Validate that a non-missing observation is a finite int or float."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(
            f"Expected numeric observation or None, got {type(value).__name__}."
        )
    numeric = float(value)
    if not math.isfinite(numeric):
        raise ValueError(f"Expected finite numeric observation, got {value!r}.")
    return numeric


def _format_number(value: float) -> Union[int, float]:
    """Return an int when value is an exact whole number, otherwise float."""
    if value.is_integer():
        return int(value)
    return value


@dataclass
class TrainingOnlyMeanImputer:
    """Imputes missing values using the mean fitted on training data only."""

    mean_: Optional[float] = None
    observed_count_: int = 0

    def fit(self, train_observations: Sequence[Observation]) -> "TrainingOnlyMeanImputer":
        """Fit the imputation mean using observed training values only."""
        observed: List[float] = []
        for item in train_observations:
            if _is_missing(item):
                continue
            observed.append(_validate_observed_number(item))

        if not observed:
            raise ValueError(
                "Training input must contain at least 1 non-missing numeric value; "
                "all-missing or empty training input is rejected."
            )

        self.observed_count_ = len(observed)
        self.mean_ = sum(observed) / self.observed_count_
        return self

    def transform(self, observations: Iterable[Observation]) -> List[Union[int, float]]:
        """Replace missing values with the stored training mean without refitting."""
        if self.mean_ is None:
            raise RuntimeError("Imputer must be fitted on training data before calling transform().")

        fill_value = _format_number(self.mean_)
        transformed: List[Union[int, float]] = []
        for item in observations:
            if _is_missing(item):
                transformed.append(fill_value)
            else:
                numeric = _validate_observed_number(item)
                transformed.append(
                    item if isinstance(item, int) and not isinstance(item, bool) else _format_number(numeric)
                )
        return transformed

    def fit_transform(self, train_observations: Sequence[Observation]) -> List[Union[int, float]]:
        """Fit on training observations and return the imputed training values."""
        return self.fit(train_observations).transform(train_observations)


def build_default_fixture() -> dict:
    """Return the small local fixture covering normal, smallest-valid, boundary, and invalid cases."""
    return {
        "normal_leakage_check": {
            "train": [2, None, 4],
            "validation": [100, None],
            "expected_mean": 3,
            "expected_validation": [100, 3],
            "leaky_wrong_validation": [100, 100],
        },
        "smallest_valid_train": {
            "train": [5],
            "validation": [None],
            "expected_mean": 5,
            "expected_validation": [5],
        },
        "boundary_one_observed_one_missing": {
            "train": [42, None],
            "validation": [None, None],
            "expected_mean": 42,
            "expected_validation": [42, 42],
        },
        "invalid_all_missing_train": {
            "train": [None, None],
            "expected_error": "ValueError",
        },
        "invalid_empty_train": {
            "train": [],
            "expected_error": "ValueError",
        },
    }


def run_fixture_report() -> dict:
    """Execute all fixture scenarios and return a structured verification report."""
    fixture = build_default_fixture()

    # 1. Normal / leakage-prevention scenario
    normal = fixture["normal_leakage_check"]
    normal_imputer = TrainingOnlyMeanImputer().fit(normal["train"])
    normal_mean = _format_number(normal_imputer.mean_)  # type: ignore[arg-type]
    normal_val_out = normal_imputer.transform(normal["validation"])

    # 2. Smallest valid training input (observed_count == 1, len == 1)
    smallest = fixture["smallest_valid_train"]
    smallest_imputer = TrainingOnlyMeanImputer().fit(smallest["train"])
    smallest_mean = _format_number(smallest_imputer.mean_)  # type: ignore[arg-type]
    smallest_val_out = smallest_imputer.transform(smallest["validation"])

    # 3. Boundary: 1 observed + 1 missing in train; all-missing in validation
    boundary = fixture["boundary_one_observed_one_missing"]
    boundary_imputer = TrainingOnlyMeanImputer().fit(boundary["train"])
    boundary_mean = _format_number(boundary_imputer.mean_)  # type: ignore[arg-type]
    boundary_val_out = boundary_imputer.transform(boundary["validation"])

    # 4. Invalid: all-missing training input
    invalid_all_missing = fixture["invalid_all_missing_train"]
    all_missing_rejected = False
    all_missing_error = None
    try:
        TrainingOnlyMeanImputer().fit(invalid_all_missing["train"])
    except ValueError as exc:
        all_missing_rejected = True
        all_missing_error = str(exc)

    # 5. Invalid: empty training input
    invalid_empty = fixture["invalid_empty_train"]
    empty_rejected = False
    empty_error = None
    try:
        TrainingOnlyMeanImputer().fit(invalid_empty["train"])
    except ValueError as exc:
        empty_rejected = True
        empty_error = str(exc)

    checks_passed = (
        normal_mean == normal["expected_mean"]
        and normal_val_out == normal["expected_validation"]
        and normal_val_out != normal["leaky_wrong_validation"]
        and smallest_mean == smallest["expected_mean"]
        and smallest_val_out == smallest["expected_validation"]
        and boundary_mean == boundary["expected_mean"]
        and boundary_val_out == boundary["expected_validation"]
        and all_missing_rejected
        and empty_rejected
    )

    return {
        "mode": "local-simulation",
        "boundary_rule": "training requires observed_count >= 1; validation may be all-missing using stored training mean",
        "scenarios": {
            "normal_leakage_check": {
                "train": normal["train"],
                "validation": normal["validation"],
                "fitted_mean": normal_mean,
                "imputed_validation": normal_val_out,
                "leaky_wrong_validation": normal["leaky_wrong_validation"],
            },
            "smallest_valid_train": {
                "train": smallest["train"],
                "validation": smallest["validation"],
                "fitted_mean": smallest_mean,
                "imputed_validation": smallest_val_out,
            },
            "boundary_one_observed_one_missing": {
                "train": boundary["train"],
                "validation": boundary["validation"],
                "fitted_mean": boundary_mean,
                "imputed_validation": boundary_val_out,
            },
            "invalid_all_missing_train": {
                "train": invalid_all_missing["train"],
                "rejected": all_missing_rejected,
                "error_type": "ValueError" if all_missing_rejected else None,
                "error_message": all_missing_error,
            },
            "invalid_empty_train": {
                "train": invalid_empty["train"],
                "rejected": empty_rejected,
                "error_type": "ValueError" if empty_rejected else None,
                "error_message": empty_error,
            },
        },
        "all_passed": checks_passed,
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run R39-T002 training-only imputation boundary-case fixture."
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Exit non-zero if any built-in fixture check fails.",
    )
    args = parser.parse_args(argv)

    report = run_fixture_report()
    print(json.dumps(report, indent=2))
    if args.check and not report["all_passed"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
