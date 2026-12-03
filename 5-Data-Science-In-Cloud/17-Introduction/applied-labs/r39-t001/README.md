# R39-T001: Cloud Security-Scenario Rubric (Runnable Concept Example)

This local-only applied lab extends [Introduction to Data Science in the Cloud](../../README.md) by encoding three fictional cloud data science security scenarios (`asset`, `threat`, `control`, `residual_risk`) and checking them against a structural rubric.

## Prerequisites

- Python 3 standard library only (no external packages, model downloads, cloud credentials, or paid services required).

## How It Connects to the Lesson

Each built-in fixture scenario maps to a section in `5-Data-Science-In-Cloud/17-Introduction/README.md`:

1. `sentiment-streaming` -> *Real-time social media sentiment analysis*
2. `medical-papers-nlp` -> *Scientific papers analysis*
3. `cloud-ml-storage` -> *Why Choose the Cloud for Data Science? (Security & Data Integration)*

## Scope and Limitations (Simulated / Local Heuristic)

- **Structural verification only:** Checks that `asset`, `threat`, `control`, and `residual_risk` are present and non-empty (`FAIL` if missing, e.g. missing `asset`), and uses a local keyword/topic mapping to flag controls unrelated to the named threat (`NEEDS_REVIEW`).
- **Human review required:** Automated checks do **not** grade explanation quality, architectural depth, or real cloud provider behavior.
- **No live cloud claims:** Makes no claims about real Azure/AWS/GCP service behavior, hardware, or trained-model performance.

## Invocation

Run the built-in three-scenario fixture:

```bash
python3 5-Data-Science-In-Cloud/17-Introduction/applied-labs/r39-t001/example.py
```

Run the unit test suite:

```bash
python3 -m unittest discover -s 5-Data-Science-In-Cloud/17-Introduction/applied-labs/r39-t001 -p "test_*.py"
```

## Expected Output

`example.py` prints JSON with `"total": 3`, `"counts": {"PASS": 3, "FAIL": 0, "NEEDS_REVIEW": 0}`, and `"all_passed": true`. Passing `--strict` with a missing `asset` or unrelated `control` exits with code `1`.
