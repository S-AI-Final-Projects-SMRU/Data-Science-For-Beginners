# Applied Lab R39-T006: Security-Scenario Rubric (Baseline & Extracted Responsibility)

This local Python 3 standard-library example extends [Defining Data](../../README.md) with three fictional data-security scenarios encoded using `asset`, `threat`, `control`, and `residual-risk` fields.

## How This Illustrates the Lesson

The three fixture scenarios map directly to the data classifications and sources in `1-Introduction/03-defining-data/README.md`:

1. **Structured / Quantitative & Qualitative (`scenario-1-structured-db`)**: A customer spreadsheet table with phone numbers and earnings columns -> complete fields and aligned control -> **`PASS`**.
2. **Unstructured / Raw Sensor Data (`scenario-2-unstructured-sensor`)**: Sensor text logs referencing the lesson's `'e'` error-marker example, with `asset` left blank -> **`FAIL`** (`missing_fields: ["asset"]`).
3. **Semi-structured / JSON API Feed (`scenario-3-semi-structured-json`)**: Smartwatch heart-rate JSON API feed paired with an unrelated physical office shredding control -> **`REVIEW`** (flagged for human review).

## Refactoring Focus (Baseline -> Extracted Responsibility)

- **Baseline**: `evaluate_scenario_baseline` / `evaluate_rubric_baseline` performs field completeness and threat-control alignment inline.
- **Extracted Named Responsibility**: `assess_threat_control_alignment(threat, control)` isolates threat-control domain matching into a single-purpose function.
- **Equivalence**: `verify_before_after_equivalence` runs both implementations on `DEFAULT_SCENARIOS` and verifies identical output (`before_after_equivalent: true`).

## Prerequisites

- Python 3 standard library only (`python3`).
- Local fixture only; no model download, paid provider, GPU, or physical device is required.

## Exact Invocation

Run the example:

```bash
python3 1-Introduction/03-defining-data/applied-labs/r39-t006/example.py
```

Run the unit tests:

```bash
python3 -m unittest discover -s 1-Introduction/03-defining-data/applied-labs/r39-t006 -p "test_*.py"
```

## Expected Output

`example.py` prints deterministic JSON with:

- `"task": "R39-T006"`
- `"simulation": true`
- `"extracted_responsibility": "assess_threat_control_alignment"`
- `"before_after_equivalent": true`
- `"total": 3`, `"pass_count": 1`, `"fail_count": 1`, `"review_count": 1`

`unittest` reports 8 passing tests (`OK`).

## Where Simplifications Stop (Simulation Boundaries)

- **Simulated structural rubric only**: `assess_threat_control_alignment` uses a deterministic local keyword-domain map (`DOMAIN_KEYWORDS`). It does **not** perform semantic understanding, LLM grading, or real security auditing.
- **Human review required**: Automated checks verify only structural completeness and keyword-domain overlap; human review is required to judge explanation quality.
- **No external claims**: This example makes no claim about real hardware, cloud service behavior, or trained-model performance.
