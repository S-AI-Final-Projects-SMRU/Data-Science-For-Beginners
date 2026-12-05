# R39-T004: Security-Scenario Rubric — Invariant and State Trace

This applied lab extends [Data Science in the Cloud: The "Azure ML SDK" way](../../README.md) with a local, deterministic security-scenario rubric checker and intermediate state trace.

## Scope and Simulation Notice

- **Simulated local fixture only**: All three scenarios are fictional and run locally using Python 3's standard library. No Azure subscription, `azureml` SDK installation, model download, paid provider, or GPU is required.
- **What the checker verifies**: Structural completeness (`asset`, `threat`, `control`, `residual_risk`) and deterministic threat-control keyword alignment across four recorded pipeline steps (`normalize_fields` -> `check_completeness` -> `check_control_relevance` -> `finalize_verdict`).
- **Where simplifications stop**: Automated structural checks do **not** judge explanation quality or verify real Azure RBAC, Key Vault, dataset integrity, or ACI endpoint configurations. Human review is required for explanation quality and real cloud posture.

## Scenarios

1. `S1-workspace-rbac-pass` (Section 2.1 / 2.5.1): Complete scenario with RBAC/Key Vault control for credential exposure -> `PASS`.
2. `S2-missing-asset-fail` (Section 2.5.2): Missing `asset` field -> `FAIL`.
3. `S3-unrelated-control-review` (Section 3.2 / 3.3): Complete fields, but AutoML `experiment_timeout_minutes` control is unrelated to unauthenticated REST endpoint/transit threat -> `REVIEW`.

## Invocation

Run the example directly:

```bash
python3 5-Data-Science-In-Cloud/19-Azure/applied-labs/r39-t004/example.py
```

Run the automated unit tests:

```bash
python3 -m unittest discover -s 5-Data-Science-In-Cloud/19-Azure/applied-labs/r39-t004 -p "test_*.py"
```

## Expected Output

Running `example.py` prints a JSON report with `"total": 3`, `"pass_count": 1`, `"fail_count": 1`, `"review_count": 1`, `"simulation": true`, and a 4-step `trace` per scenario verified by `verify_state_trace_invariant`.
