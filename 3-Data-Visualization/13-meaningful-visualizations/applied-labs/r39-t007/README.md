# Applied Lab R39-T007: Chart-Data Consistency (Worked Example & Checks)

This local Python 3 standard-library example extends [Making Meaningful Visualizations](../../README.md) by building a category summary from a small local fixture and verifying that chart labels, counts, and displayed totals all refer to the exact same underlying data.

## How This Illustrates the Lesson

In `3-Data-Visualization/13-meaningful-visualizations/README.md`, meaningful visualizations depend on choosing the right comparison chart (such as Bar or Pie for categories and totals), avoiding deceptive presentation (such as rearranged axes or mismatched proportions), and keeping labels and values aligned. Even without malicious intent, a chart becomes misleading if its labels, bar heights, or displayed total come from different slices or stale aggregates (for example, filtering a chart to categories `A` and `B` while still displaying the unfiltered total `6`).

## Worked Input-to-Output Explanation

### 1. Input Fixture

`DEFAULT_ROWS = ("A", "A", "B", "C", "C", "C")` (6 raw rows).

### 2. Unfiltered Grouping

`build_category_summary(DEFAULT_ROWS)` normalizes each label, counts occurrences, and sorts labels deterministically:

- `A`: appears 2 times
- `B`: appears 1 time
- `C`: appears 3 times

Result:

- `labels`: `["A", "B", "C"]`
- `counts`: `{"A": 2, "B": 1, "C": 3}`
- `values`: `[2, 1, 3]`
- `total`: `6` (`2 + 1 + 3 = 6`, matching `included_row_count = 6`)

`verify_chart_data_consistency(unfiltered)` confirms `displayed_labels == ["A", "B", "C"]`, `displayed_counts == [2, 1, 3]`, and `displayed_total == 6`, returning `"consistent": true`.

### 3. Filtered Grouping (`A` / `B`)

`build_category_summary(DEFAULT_ROWS, allowed_categories=("A", "B"))` filters out `C` rows before grouping:

- `source_row_count`: `6`
- `included_row_count`: `3`
- `labels`: `["A", "B"]`
- `counts`: `{"A": 2, "B": 1}`
- `values`: `[2, 1]`
- `total`: `3` (`2 + 1 = 3`)

`verify_chart_data_consistency(filtered_ab)` confirms that the filtered chart's labels, counts, and total all match (`"consistent": true`). Passing a stale unfiltered total (`6`) or misaligned labels (`["C", "B", "A"]`) causes `verify_chart_data_consistency` to return `"consistent": false` with explicit error messages.

## Prerequisites

- Python 3 standard library only (`python3`).
- Local fixture only; no model download, paid provider, GPU, or physical device is required.

## Exact Invocation

Run the worked example:

```bash
python3 3-Data-Visualization/13-meaningful-visualizations/applied-labs/r39-t007/example.py
```

Run the regression tests:

```bash
python3 -m unittest discover -s 3-Data-Visualization/13-meaningful-visualizations/applied-labs/r39-t007 -p "test_*.py"
```

## Expected Output

`example.py` prints deterministic JSON with:

- `"task": "R39-T007"`
- `"simulation": true`
- `"input_rows": ["A", "A", "B", "C", "C", "C"]`
- `"unfiltered"`: `counts` `{"A": 2, "B": 1, "C": 3}`, `total` `6`
- `"filtered_ab"`: `counts` `{"A": 2, "B": 1}`, `total` `3`
- `"unfiltered_consistency.consistent": true`, `"filtered_ab_consistency.consistent": true`

`unittest` reports 9 passing tests (`OK`).

## Where Simplifications Stop (Simulation Boundaries)

- **Local in-memory summary only**: This example simulates chart-data binding using deterministic Python dictionaries and lists. It does **not** render graphical charts, inspect DOM/SVG elements, or query external BI/database backends.
- **Categorical equality only**: It checks exact label, count, and total alignment on small string fixtures; it does not evaluate visual accessibility, color palettes, or statistical validity.
- **No external claims**: This example makes no claim about real hardware, cloud service behavior, or trained-model performance.
