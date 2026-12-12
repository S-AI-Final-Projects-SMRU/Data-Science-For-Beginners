# R39-T010: Security-Scenario Rubric — Scenario Assessment

This applied lab extends [Data Science in the Real World](../../README.md) with a local, deterministic security-scenario rubric checker and three applied questions.

## How This Illustrates the Lesson (and Where Simplifications Stop)

- **Lesson connection**: The lesson surveys real-world data science across **Industry** (banking fraud detection), **Research** (MIT Gender Shades / Fairlearn bias evaluation), and **Sustainability** (Planetary Computer geospatial catalogs). This lab encodes one fictional security scenario per domain using `asset`, `threat`, `control`, and `residual_risk` fields.
- **Simulated local fixture only**: All scenarios run locally using Python 3's standard library (`json`, `sys`, `unittest`). No model download, cloud service, GPU, or physical device is required.
- **Limits of automated grading**: The checker verifies only the stated structural rubric (required fields present and deterministic threat-control keyword alignment). **Human review** is required to judge explanation quality, threat-model realism, and real-world system posture.

## Scenarios

1. `S1-banking-fraud-pass` (`Data Science + Industry`): Complete scenario with short-lived signed API tokens and RBAC for `credential_exposure` -> `PASS`.
2. `S2-research-bias-missing-asset-fail` (`Data Science + Research`): Empty `asset` field -> `FAIL` (`missing_asset`).
3. `S3-planetary-unrelated-control-review` (`Data Science + Sustainability`): All four fields populated, but dashboard font/CSV export control is unrelated to `data_poisoning` -> `REVIEW` (`control_unrelated_to_threat`).

## Applied Questions (with Rationale and Executable Checks)

1. **Predict an output (`Q1-predict-output`)**: What verdict and reason does `evaluate_scenario` return for `S1-banking-fraud-pass`?
   - **Answer**: `verdict="PASS"`, `reason="complete_and_consistent"`.
   - **Rationale**: All four fields are non-empty and the control includes aligned `credential_exposure` terms (`token`, `rbac`, `signed`, `rotation`).
   - **Executable check**: `example.check_applied_question_1()` (verified in `test_applied_question_checks_pass`).
2. **Diagnose a failure (`Q2-diagnose-failure`)**: Why does `S2-research-bias-missing-asset-fail` fail despite aligned `threat`, `control`, and `residual_risk` fields?
   - **Answer**: `verdict="FAIL"`, `reason="missing_asset"`, `missing_fields=["asset"]`.
   - **Rationale**: Structural completeness runs before threat-control alignment; an empty `asset` fails immediately because controls cannot be scoped without an asset.
   - **Executable check**: `example.check_applied_question_2()` (verified in `test_applied_question_checks_pass`).
3. **Choose a boundary policy (`Q3-boundary-policy`)**: When all four fields are populated but the control is unrelated to the named threat (`S3-planetary-unrelated-control-review`), should the checker emit `PASS`, `FAIL`, or `REVIEW`?
   - **Answer**: `verdict="REVIEW"`, `reason="control_unrelated_to_threat"`.
   - **Rationale**: Structural completeness passes (unlike `FAIL`), while `PASS` would endorse an unaligned control; `REVIEW` routes the mismatch to human review.
   - **Executable check**: `example.check_applied_question_3()` (verified in `test_applied_question_checks_pass`).

## Invocation

Run the example directly:

```bash
python3 6-Data-Science-In-Wild/20-Real-World-Examples/applied-labs/r39-t010/example.py
```

Run the automated unit tests:

```bash
python3 -m unittest discover -s 6-Data-Science-In-Wild/20-Real-World-Examples/applied-labs/r39-t010 -p "test_*.py"
```

## Expected Output

Running `example.py` prints a JSON report with `"simulation": true`, `"total": 3`, `"pass_count": 1`, `"fail_count": 1`, `"review_count": 1`, per-scenario verdicts, and `"passed": true` for all three `applied_question_checks`.
