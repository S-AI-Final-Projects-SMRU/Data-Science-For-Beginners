# R39-T005: Security-Scenario Rubric — Offline Service Adapter

This applied lab extends [Defining Data](../../README.md) with three fictional security scenarios encoded as `asset`, `threat`, `control`, and `residual-risk` fields, evaluated by a local structural rubric checker.

## Scope and Simulation Notice

- **Simulated local fixture only**: All three scenarios and the threat-control alignment check run locally using Python 3's standard library. No model download, paid provider, GPU, or external network service is required.
- **Callable interface & deterministic local adapter**: `evaluate_scenario(scenario, evaluator=...)` places the external threat-control alignment dependency behind the `ThreatControlEvaluator` callable interface and supplies `deterministic_local_adapter(threat, control)` as the offline default.
- **What the checker verifies**:
  - Structural completeness of `asset`, `threat`, `control`, and `residual-risk`.
  - Deterministic keyword/domain alignment between `threat` and `control` via the local adapter.
- **What this mock does NOT establish**:
  1. **Human/LLM semantic judgment**: Does not judge explanation quality, completeness of rationale, or subtle control bypasses.
  2. **Live remote service behavior**: Does not test TLS, authentication, rate limits, timeouts, retries, or payload schema drift of an external API.
  3. **Production enforcement**: Does not verify actual database permissions, sensor hardware integrity, or API transport security.

## Scenarios

1. `S1-structured-customer-db-pass` (*Structured Data & Sources of Data (Databases)*): Complete fields with parameterized-query and least-privilege database control for SQL injection threat -> `PASS`.
2. `S2-missing-asset-fail` (*Unstructured Data (Sensor Logs)*): Empty `asset` field -> `FAIL`.
3. `S3-unrelated-control-review` (*Semi-structured Data & Sources of Data (APIs / JSON)*): Complete fields, but spreadsheet label conversion control is unrelated to unauthenticated API scraping / MITM interception -> `REVIEW`.

## Invocation

Run the example directly:

```bash
python3 1-Introduction/03-defining-data/applied-labs/r39-t005/example.py
```

Run the automated unit tests:

```bash
python3 -m unittest discover -s 1-Introduction/03-defining-data/applied-labs/r39-t005 -p "test_*.py"
```

## Expected Output

Running `example.py` prints a JSON report with `"task": "R39-T005"`, `"simulation": true`, `"total": 3`, `"pass_count": 1`, `"fail_count": 1`, `"review_count": 1`, `"unverified_real_service_behaviors"`, and per-scenario `"results"`.
