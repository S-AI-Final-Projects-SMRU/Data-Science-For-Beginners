# R39-T009: Chart-Data Consistency — Evaluation Experiment

This applied lab extends [Visualizing Relationships: All About Honey 🍯](../../README.md) with a bounded local experiment verifying that chart category labels, per-category counts, and displayed aggregate totals derive from the same underlying data.

## Connection to the Lesson & Where Simplifications Stop

- **How it illustrates the lesson**: The Honey lesson groups rows by categorical variables (such as `state` or `year`) and computes aggregate values across those groups. This example models that grouping and aggregation contract directly: raw category rows (`A, A, B, C, C, C`) are grouped into per-category counts (`A=2, B=1, C=3`) with a consistent aggregate total (`total=6`), and filtering to `A/B` updates both the counts and displayed total (`A=2, B=1, total=3`).
- **Simulation / local fixture note**: All inputs are small in-memory Python tuples/lists using the Python 3 standard library only. No `pandas`, `seaborn`, `matplotlib`, external dataset, model download, paid provider, GPU, or physical device is used.
- **Where simplifications stop**: Automated checks verify structural and numerical consistency (labels match count keys, `sum(counts)` equals `displayed_total`, and both match the active filtered rows). They do not render charts, inspect visual aesthetics or colorblind accessibility, or make any claim about real-world model accuracy or hardware performance.

## Controlled Comparison (Three Configurations)

`run_controlled_comparison()` evaluates three small controlled configurations on consistency and row-scan work:

1. `config_1_small_unfiltered_n6`: 6 rows (`A, A, B, C, C, C`), unfiltered → `A=2, B=1, C=3`, `total=6`, `consistent=True`.
2. `config_2_small_filtered_ab_n6`: 6 rows (`A, A, B, C, C, C`), filtered to `A/B` → `A=2, B=1`, `total=3`, `consistent=True`.
3. `config_3_scaled_filtered_ab_n600`: 600 rows (100× scaled fixture), filtered to `A/B` → `A=200, B=100`, `total=300`, `consistent=True`.

**Observed trade-off**: Filtering before aggregation reduces distinct chart labels (`3 -> 2`) and displayed totals (`6 -> 3`), while row-scan work scales linearly with input size (`6 -> 600`) and the aggregated summary map remains bounded by the number of distinct labels.

## Exact Invocation

Run the experiment:

```bash
python3 3-Data-Visualization/12-visualization-relationships/applied-labs/r39-t009/example.py
```

Run with strict non-zero exit when evaluating the deliberate wrong result:

```bash
python3 3-Data-Visualization/12-visualization-relationships/applied-labs/r39-t009/example.py --fail-on-error
```

Run the automated checks:

```bash
python3 -m unittest discover -s 3-Data-Visualization/12-visualization-relationships/applied-labs/r39-t009 -p "test_*.py"
```

## Expected Output

- Default invocation prints JSON with `"task": "R39-T009"`, `normal_unfiltered` (`A=2, B=1, C=3, total=6`), `normal_filtered_ab` (`A=2, B=1, total=3`), `boundary_empty_filter` (`total=0`), `deliberate_failure_detection` (`consistent=false`), and `controlled_comparison` (all 3 configurations `consistent=true`), exiting with code `0`.
- `--fail-on-error` prints the same JSON with `"overall_ok": false` and exits with code `1`.
- `unittest` runs 7 tests and exits with code `0` (`OK`).
