# R39-T003: Training-Only Imputation — Compare Two Approaches

This local-only applied lab extends [Working with Data: Python and the Pandas Library](../../README.md) by demonstrating **fit/transform separation** for missing-value mean imputation and comparing two independent implementations over identical inputs.

## Prerequisites

- Python 3 standard library only (`math`, `statistics`, `unittest`, `json`, `argparse`, `dataclasses`). No `pandas`, `scikit-learn`, model downloads, GPU, or cloud credentials are required.

## How It Illustrates the Lesson & Where Simplifications Stop

- **Lesson connection:** The main lesson introduces Python data processing, Series/DataFrame operations, and handling missing (`NaN`) values when combining data. This applied lab adds the modeling-critical **fit/transform separation** rule: compute the missing-value mean **only** on training observations (`fit`), then apply that stored value to validation observations (`transform`) without refitting.
- **Comparison focus:** `example.py` runs both a stateful direct imputer (`TrainingOnlyMeanImputer`) and a simpler independent reference calculation (`independent_train_only_impute` using `statistics.mean`) against an explicit expected-result table (`EXPECTED_COMPARISON_TABLE`) using identical inputs.
- **Where simplifications stop (Simulation / Mock Notice):** This example uses a simulated local in-memory Python list fixture rather than a multi-column `pandas.DataFrame` or `sklearn.impute.SimpleImputer` pipeline. It makes no claims about real hardware, cloud service behavior, or trained-model performance.

## Explicit Expected-Result Table

| Case | Training Input | Validation Input | Expected Mean | Expected Validation Output |
| :--- | :--- | :--- | :--- | :--- |
| `normal_leakage_check` | `[2, None, 4]` | `[100, None]` | `3` | `[100, 3]` (not `[100, 100]`) |
| `boundary_single_observed_train` | `[5]` | `[None]` | `5` | `[5]` |
| `boundary_all_missing_validation` | `[42, None]` | `[None, None]` | `42` | `[42, 42]` |
| `fractional_mean_case` | `[1, 2, None]` | `[None, 10]` | `1.5` | `[1.5, 10]` |
| `failure_all_missing_train` | `[None, None]` | `[100, None]` | Rejected (`ValueError`) | Rejected (`ValueError`) |
| `failure_empty_train` | `[]` | `[None]` | Rejected (`ValueError`) | Rejected (`ValueError`) |

## Invocation

Run the comparison fixture:

```bash
python3 2-Working-With-Data/07-python/applied-labs/r39-t003/example.py --check
```

Run the unit tests:

```bash
python3 -m unittest discover -s 2-Working-With-Data/07-python/applied-labs/r39-t003 -p "test_*.py"
```

## Expected Output

`example.py --check` exits with code `0` and prints JSON with `all_passed: true` where `direct` and `independent` agree with `expected` on every case (including `normal_leakage_check`: `fitted_mean: 3`, `imputed_validation: [100, 3]`, and `ValueError` rejection for all-missing/empty training inputs).
