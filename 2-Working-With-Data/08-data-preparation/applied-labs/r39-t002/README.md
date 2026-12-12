# R39-T002: Training-Only Imputation (Boundary-Case Lesson Extension)

This local-only applied lab extends [Working with Data: Data Preparation](../../README.md) by demonstrating **fit/transform separation** for missing-value mean imputation so validation observations never leak into training statistics.

## Prerequisites

- Python 3 standard library only (no `pandas`, `scikit-learn`, model downloads, GPU, or cloud credentials required).

## How It Connects to the Lesson & Where Simplifications Stop

- **Lesson connection:** The main lesson introduces missing-value detection (`isnull`/`notnull`) and filling (`fillna`). This extension adds the next critical step for modeling workflows: computing imputation statistics (`fit`) **only** on the training split and reusing that stored value (`transform`) on validation data.
- **Where simplifications stop (Simulation / Mock Notice):** This example uses a simulated local in-memory Python list imputer (`TrainingOnlyMeanImputer`) over small scalar fixtures rather than a multi-column `pandas.DataFrame` or `sklearn.impute.SimpleImputer` pipeline. It makes no claims about real hardware, cloud service behavior, or trained-model performance.

## Exact Boundary Decision

- **Valid training boundary (`observed_count >= 1`):**
  - **Smallest valid training input:** `[5]` (1 observation, 1 non-missing value) -> fitted mean `5`, validation `[None]` becomes `[5]`.
  - **Mixed boundary training input:** `[42, None]` (1 non-missing, 1 missing) -> fitted mean `42`, all-missing validation `[None, None]` becomes `[42, 42]`.
  - **Normal leakage-check input:** training `[2, None, 4]` -> fitted mean `3`; validation `[100, None]` becomes `[100, 3]`, **not** `[100, 100]`.
- **Invalid training boundary (`observed_count == 0`):**
  - `[None]`, `[None, None]`, and `[]` are **rejected with `ValueError`** because an arithmetic mean is undefined with zero observed values, and falling back to `0` would silently fabricate data.
- **Validation boundary:**
  - All-missing validation input (`[None, None]`) **is accepted** once fitted, because `transform()` never refits on validation data.

## Invocation

Run the built-in boundary-case fixture:

```bash
python3 2-Working-With-Data/08-data-preparation/applied-labs/r39-t002/example.py --check
```

Run the unit test suite:

```bash
python3 -m unittest discover -s 2-Working-With-Data/08-data-preparation/applied-labs/r39-t002 -p "test_*.py"
```

## Expected Output

`example.py --check` exits with code `0` and prints JSON showing:

- `normal_leakage_check`: `fitted_mean: 3`, `imputed_validation: [100, 3]` (contrasted with leaky `[100, 100]`)
- `smallest_valid_train`: `fitted_mean: 5`, `imputed_validation: [5]`
- `boundary_one_observed_one_missing`: `fitted_mean: 42`, `imputed_validation: [42, 42]`
- `invalid_all_missing_train` and `invalid_empty_train`: `rejected: true`, `error_type: "ValueError"`
- `all_passed: true`
