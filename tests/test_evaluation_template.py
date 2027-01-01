import pytest

import evaluation_template as et


def test_generate_and_evaluate_synthetic_indicator_median():
    df, prov = et.generate_synthetic_template_dataset(n=1200, seed=7, missing_rate=0.12)
    assert prov["synthetic_only"] is True
    assert df.isna().any().any()

    report = et.evaluate_synthetic_dataset(
        df,
        features=["signal", "context", "proxy"],
        provenance=prov,
        missing_strategy="indicator_median",
        seed=7,
    )
    assert report["mode"] == "synthetic_aggregate_only"
    assert report["individual_scores_exported"] is False
    assert "predictions" not in report and "scores" not in report
    assert report["split"]["retained_rows"] == len(df)
    assert report["missingness"]["overall_any_missing_rate"] > 0.05
    overall = report["metrics"]["overall"]
    assert overall["accuracy_ci"] is not None and len(overall["accuracy_ci"]) == 2
    assert overall["fpr_ci"] is not None and overall["fnr_ci"] is not None
    assert report["metrics"]["groups"]
    assert all(g["group"] in {"Group A", "Group B", "Group C"} for g in report["metrics"]["groups"])


def test_complete_case_records_dropped_by_group():
    df, prov = et.generate_synthetic_template_dataset(n=1200, seed=11, missing_rate=0.15)
    report = et.evaluate_synthetic_dataset(
        df,
        features=["signal", "context", "proxy"],
        provenance=prov,
        missing_strategy="complete_case",
        seed=11,
    )
    dropped = sum(report["missingness"]["dropped_by_group"].values())
    assert dropped == report["missingness"]["rows_with_any_missing"]
    assert report["split"]["retained_rows"] == len(df) - dropped


def test_rejects_non_synthetic_and_identifier_columns():
    df, prov = et.generate_synthetic_template_dataset(n=400, seed=3, missing_rate=0.0)
    with pytest.raises(ValueError, match="synthetic_only=True"):
        et.validate_template_inputs(df, ["signal"], provenance={"source": "x", "seed": 3, "synthetic_only": False})

    bad = df.copy()
    bad["person_id"] = range(len(bad))
    with pytest.raises(ValueError, match="Prohibited direct identifier"):
        et.validate_template_inputs(bad, ["signal"], provenance=prov)

    with pytest.raises(ValueError, match="never appear in model input features"):
        et.validate_template_inputs(df, ["signal", "group"], provenance=prov)


def test_small_cell_suppression():
    df, prov = et.generate_synthetic_template_dataset(n=600, seed=19, missing_rate=0.0)
    # Create a tiny synthetic group below MIN_CELL to verify suppression.
    df.loc[df.index[:15], "group"] = "Tiny Group"
    report = et.evaluate_synthetic_dataset(
        df,
        features=["signal", "context"],
        provenance=prov,
        missing_strategy="indicator_median",
        seed=19,
    )
    assert "Tiny Group" in report["metrics"]["suppressed_groups"]
    assert report["metrics"]["suppressed_count"] >= 1
    assert all(g["group"] != "Tiny Group" for g in report["metrics"]["groups"])


def test_one_small_group_cannot_be_worked_out_from_the_totals():
    df, prov = et.generate_synthetic_template_dataset(n=1200, seed=19, missing_rate=0.0)
    df.loc[df.index[:15], "group"] = "Tiny Group"
    metrics = et.evaluate_synthetic_dataset(df, features=["signal"], provenance=prov, seed=19)["metrics"]
    assert "Tiny Group" in metrics["suppressed_groups"] and len(metrics["suppressed_groups"]) >= 2
    assert metrics["groups"]
    rest = {k: metrics["overall"][k] - sum(g[k] for g in metrics["groups"]) for k in ("tp", "tn", "fp", "fn")}
    assert min(rest["tn"] + rest["fp"], rest["tp"] + rest["fn"]) >= et.MIN_CELL


@pytest.mark.parametrize("cells,hidden", [
    ({"A": (90, 90), "B": (80, 80)}, set()),
    ({"A": (90, 90), "B": (80, 80), "C": (3, 4)}, {"B", "C"}),
    ({"A": (90, 90), "B": (80, 80), "C": (3, 4), "D": (2, 9)}, {"B", "C", "D"}),
    ({"A": (90, 90), "C": (24, 40), "D": (24, 40)}, {"C", "D"}),
    ({"A": (90, 90), "C": (3, 4)}, {"A", "C"}),
])
def test_groups_to_hide(cells, hidden):
    assert et._groups_to_hide(cells) == hidden


def test_compare_runs_and_audit_summary_claims():
    df, prov = et.generate_synthetic_template_dataset(n=1200, seed=21, missing_rate=0.10)
    base = et.evaluate_synthetic_dataset(df, ["signal", "context", "proxy"], provenance=prov, missing_strategy="indicator_median", seed=21)
    cand = et.evaluate_synthetic_dataset(df, ["signal", "context"], provenance=prov, missing_strategy="complete_case", seed=21)
    cmp_res = et.compare_experiment_runs(base, cand)
    assert cmp_res["overall_accuracy_delta"] is not None
    assert any("Missing-data strategies differ" in c for c in cmp_res["caveats"])

    bad_text = "This model is bias-free and production-ready for operational criminal justice individual risk score decisions."
    flagged = et.audit_summary_claims(bad_text, base)
    codes = {f["code"] for f in flagged["findings"]}
    assert not flagged["passed"]
    assert {"bias_free_claim", "operational_readiness_claim", "individual_scoring_claim", "omitted_missingness_disclosure"}.issubset(codes)

    clean_text = (
        "Aggregate synthetic evaluation only. Missing values were handled with median imputation and missingness indicators. "
        "Small-cell groups are suppressed where applicable; no operational or fairness guarantee is made."
    )
    clean = et.audit_summary_claims(clean_text, base)
    assert clean["passed"], clean
