# R39-T008: Security-Scenario Rubric — Failure and Recovery Example

This applied lab extends [Introduction to Data Science in the Cloud](../../README.md) with a bounded local example for evaluating cloud data-science security scenarios against a structural rubric.

## Scope and Simulation Note

- **Local fixtures only**: All scenarios, cloud assets (simulated Event Hub, Cosmos DB, Data Lake Storage), threats, and controls are fictional local Python dictionaries. No cloud account, model download, paid provider, GPU, or physical hardware is used.
- **What the checker verifies**: Structural completeness (`asset`, `threat`, `control`, `residual_risk`) and whether `control` is mapped to `threat` in `THREAT_CONTROL_MAP`.
- **Where simplifications stop**: Automated checks cannot judge whether a `residual_risk` explanation is technically sound or whether real cloud IAM/network policies are correctly configured. Human review is required for all prose explanations.

## Scenarios Covered

1. `scenario-1-realtime-sentiment-pass` (`PASS`): Complete scenario tied to real-time social media sentiment analysis.
2. `scenario-2-scientific-papers-missing-asset-fail` (`FAIL`): Missing `asset` field tied to scientific papers analysis; fails with an explicit structural error.
3. `scenario-3-cloud-integration-unrelated-control-flag` (`FLAG_FOR_REVIEW`): Complete fields tied to cloud data integration, but the stated control (`dashboard_color_palette_standardization`) is unrelated to `data_exfiltration_in_transit`.

## Failure and Recovery Flow

`run_failure_and_recovery_demo()` first evaluates the invalid scenario (`asset=""`), records the `FAIL` status and error explanation without crashing, and then evaluates the next valid input (`asset="Simulated Cosmos DB and Text Analytics paper store"`), recovering cleanly to `PASS`.

## Exact Invocation

Run the demo:

```bash
python3 5-Data-Science-In-Cloud/17-Introduction/applied-labs/r39-t008/example.py
```

Run with strict non-zero exit on any `FAIL` scenario:

```bash
python3 5-Data-Science-In-Cloud/17-Introduction/applied-labs/r39-t008/example.py --fail-on-error
```

Run the automated checks:

```bash
python3 -m unittest discover -s 5-Data-Science-In-Cloud/17-Introduction/applied-labs/r39-t008 -p "test_*.py"
```

## Expected Output

- Default demo prints JSON containing `"task": "R39-T008"`, three scenario results (`PASS`, `FAIL`, `FLAG_FOR_REVIEW`), and `"recovered": true` in `failure_and_recovery`, exiting with code `0`.
- `--fail-on-error` prints the same JSON and exits with code `1` because scenario 2 fails structural validation.
- `unittest` runs 6 tests and exits with code `0` (`OK`).
