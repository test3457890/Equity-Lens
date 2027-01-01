# Synthetic Dataset Evaluation Template

[`evaluation_template.py`](evaluation_template.py) provides a reproducible, aggregate-only Python template for evaluating synthetic classification experiments with explicit missing-data accounting, uncertainty intervals, small-cell suppression, and unsupported-claim checks.

## Documented inputs and provenance

Every call to `validate_template_inputs(...)` or `evaluate_synthetic_dataset(...)` requires:

- `provenance={"source": ..., "seed": ..., "synthetic_only": True}` (fails closed otherwise).
- Numeric feature columns only (`group` and `outcome` are blocked from model features).
- Binary `{0, 1}` outcomes with both classes present and zero missing values in `outcome` or `group`.
- Absence of direct identifier column names (`name`, `ssn`, `dob`, `case_id`, `person_id`, `email`, `phone`, `address`, `vin`, etc.).

## Missing-data handling and uncertainty

- `indicator_median`: imputes numeric medians computed strictly on the training split and appends `<feature>__was_missing` indicator columns.
- `complete_case`: drops rows containing any missing feature and reports `dropped_by_group`.
- Every metric block reports Wilson 95% confidence intervals (`accuracy_ci`, `fpr_ci`, `fnr_ci`, `selection_ci`) alongside subgroup disparity gaps (`fpr_gap`, `fnr_gap`, `eo_gap`, `selection_gap`).
- Subgroups with fewer than `MIN_CELL` (`25`) positive or negative rows are suppressed (`suppressed_groups`, `suppressed_count`).
- Because the overall totals are shown, one hidden group could be found by subtraction. The smallest other groups are then hidden too, until at least two are hidden and together they have `MIN_CELL` rows of each outcome. Row and missing-value counts per group are still shown.

## Comparison and unsupported-claim checks

- `compare_experiment_runs(baseline, candidate)` reports aggregate deltas, CI overlap, and caveats when suppression or differing missing-data strategies occur.
- `audit_summary_claims(text, report)` flags unsupported claims (such as "bias-free", "production-ready" operational criminal-justice/vehicle-control readiness, or "individual risk score") and missing disclosures of `>= 5%` missingness or suppressed groups.

## Boundaries

Educational research only. No individual scoring, exported models, operational criminal-justice use, or vehicle-control claims are produced or permitted.
