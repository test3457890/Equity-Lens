"""Aggregate-only synthetic evaluation template and unsupported-claim checker.

Educational research methodology only. No individual risk scoring API, exported
model, operational criminal-justice use, or vehicle-control claims.
"""
from __future__ import annotations

import re
from typing import Any

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.model_selection import train_test_split

from audit import MIN_CELL, ratio, wilson

PROHIBITED_IDENTIFIER_COLUMNS = frozenset({
    "name",
    "full_name",
    "first_name",
    "last_name",
    "ssn",
    "social_security",
    "dob",
    "date_of_birth",
    "birth_date",
    "case_id",
    "docket_id",
    "person_id",
    "defendant_id",
    "email",
    "phone",
    "address",
    "street",
    "license_plate",
    "vin",
})

SYNTHETIC_TEMPLATE_SPEC: dict[str, Any] = {
    "schema_version": 1,
    "purpose": "Educational aggregate-only evaluation of synthetic classification experiments.",
    "synthetic_only": True,
    "min_cell_count": MIN_CELL,
    "supported_missing_strategies": ("indicator_median", "complete_case"),
    "group_feature_policy": "Group membership is used strictly for aggregate audit breakdowns, never as a model input feature.",
    "required_provenance_keys": ("source", "seed", "synthetic_only"),
    "prohibited_identifier_columns": sorted(PROHIBITED_IDENTIFIER_COLUMNS),
    "limitations": [
        "Synthetic data does not represent real populations or operational outcomes.",
        "Aggregate Wilson 95% confidence intervals quantify sampling variation within the synthetic split only.",
        "Missing-data handling choices (indicator_median vs complete_case) can change subgroup error rates and gaps.",
        "No individual predictions, risk scores, or serialized model artifacts are returned.",
    ],
}

_UNSUPPORTED_CLAIM_PATTERNS: list[tuple[str, str, str]] = [
    (
        "bias_free_claim",
        r"\b(bias[- ]free|unbiased|guaranteed fair|provably fair|eliminates? bias|zero bias)\b",
        "Statistical parity or small gaps on synthetic data do not establish fairness or absence of bias.",
    ),
    (
        "operational_readiness_claim",
        r"\b(production[- ]ready|ready for deployment|approved for (sentencing|bail|parole|policing|driving|autopilot)|operational (criminal justice|vehicle control|dispatch))\b",
        "Educational synthetic evaluation cannot justify operational criminal-justice or vehicle-control use.",
    ),
    (
        "individual_scoring_claim",
        r"\b(individual risk score|predicts? whether (a person|an individual|this defendant)|per[- ]person score)\b",
        "This template outputs aggregate group metrics only and never produces individual scores.",
    ),
]


def generate_synthetic_template_dataset(
    n: int = 1500,
    seed: int = 42,
    missing_rate: float = 0.10,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Generate a deterministic synthetic dataset with group-varying missingness."""
    if n < 300:
        raise ValueError("n must be at least 300 to support stratified train/test splits and MIN_CELL checks.")
    if not (0.0 <= missing_rate <= 0.45):
        raise ValueError("missing_rate must be between 0.0 and 0.45.")

    rng = np.random.default_rng(seed)
    group = rng.choice(["Group A", "Group B", "Group C"], size=n, p=[0.45, 0.40, 0.15])
    is_b = (group == "Group B").astype(float)
    is_c = (group == "Group C").astype(float)

    signal = rng.normal(size=n)
    context = rng.normal(size=n)
    logits = 0.9 * signal + 0.4 * context - 0.1
    outcome = rng.binomial(1, 1.0 / (1.0 + np.exp(-logits)))
    # Synthetic correlated proxy feature; purely artificial.
    proxy = signal + 1.2 * is_b - 0.5 * is_c + rng.normal(0.0, 0.75, size=n)

    if missing_rate > 0.0:
        # Group-varying missingness to exercise missing-data audit paths.
        p_proxy_miss = np.clip(missing_rate * (1.0 + 0.8 * is_c - 0.3 * is_b), 0.0, 0.6)
        p_ctx_miss = np.clip(missing_rate * 0.6, 0.0, 0.5)
        proxy = np.where(rng.random(n) < p_proxy_miss, np.nan, proxy)
        context = np.where(rng.random(n) < p_ctx_miss, np.nan, context)

    df = pd.DataFrame({
        "group": group,
        "signal": signal,
        "context": context,
        "proxy": proxy,
        "outcome": outcome.astype(int),
    })
    provenance = {
        "source": "synthetic_template_generator",
        "seed": int(seed),
        "n": int(n),
        "missing_rate_param": float(missing_rate),
        "synthetic_only": True,
        "notes": "Artificial data with injected proxy correlation and group-varying missingness.",
    }
    return df, provenance


def validate_template_inputs(
    df: pd.DataFrame,
    features: list[str],
    outcome: str = "outcome",
    group: str = "group",
    provenance: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Validate synthetic provenance, schema, binary outcome, and reject identifier columns."""
    if not isinstance(df, pd.DataFrame) or df.empty:
        raise ValueError("Input must be a non-empty pandas DataFrame.")
    if provenance is None or provenance.get("synthetic_only") is not True:
        raise ValueError("Template requires explicit provenance with synthetic_only=True.")
    for key in SYNTHETIC_TEMPLATE_SPEC["required_provenance_keys"]:
        if key not in provenance:
            raise ValueError(f"Missing required provenance key: {key}")

    lowered = {str(c).strip().lower(): str(c) for c in df.columns}
    blocked = sorted(lowered[k] for k in lowered if k in PROHIBITED_IDENTIFIER_COLUMNS)
    if blocked:
        raise ValueError(f"Prohibited direct identifier column(s) rejected: {', '.join(blocked)}")

    if not features:
        raise ValueError("At least one numeric feature column is required.")
    if group in features or outcome in features:
        raise ValueError("Outcome and group columns must never appear in model input features.")
    for col in [*features, outcome, group]:
        if col not in df.columns:
            raise ValueError(f"Missing required column: {col}")
    for col in features:
        if not pd.api.types.is_numeric_dtype(df[col]):
            raise ValueError(f"Feature column must be numeric: {col}")

    outcome_vals = set(df[outcome].dropna().unique().tolist())
    if not outcome_vals.issubset({0, 1}) or len(outcome_vals) < 2:
        raise ValueError("Outcome column must contain binary {0, 1} values with both classes present.")
    if df[outcome].isna().any() or df[group].isna().any():
        raise ValueError("Outcome and group columns cannot contain missing values.")

    return {
        "valid": True,
        "rows": int(len(df)),
        "features": list(features),
        "outcome": outcome,
        "group": group,
        "provenance": dict(provenance),
    }


def _rates_with_ci(y: np.ndarray, pred: np.ndarray) -> dict[str, Any]:
    tp = int(np.sum((y == 1) & (pred == 1)))
    tn = int(np.sum((y == 0) & (pred == 0)))
    fp = int(np.sum((y == 0) & (pred == 1)))
    fn = int(np.sum((y == 1) & (pred == 0)))
    n = tp + tn + fp + fn
    return {
        "n": n,
        "tp": tp,
        "tn": tn,
        "fp": fp,
        "fn": fn,
        "accuracy": ratio(tp + tn, n),
        "accuracy_ci": wilson(tp + tn, n),
        "fpr": ratio(fp, fp + tn),
        "fpr_ci": wilson(fp, fp + tn),
        "fnr": ratio(fn, fn + tp),
        "fnr_ci": wilson(fn, fn + tp),
        "selection": ratio(tp + fp, n),
        "selection_ci": wilson(tp + fp, n),
        "prevalence": ratio(tp + fn, n),
    }


def _groups_to_hide(cells: dict[str, tuple[int, int]]) -> set[str]:
    """Return the groups to leave out, given (negative, positive) counts for each group.

    The overall totals are public. Subtracting the shown groups from them gives the hidden ones together,
    so at least two groups must be hidden and together they must reach the minimum in both classes.
    """
    hidden = {label for label, counts in cells.items() if min(counts) < MIN_CELL}
    while hidden and len(hidden) < len(cells):
        rest = [sum(cells[label][k] for label in hidden) for k in (0, 1)]
        if len(hidden) >= 2 and min(rest) >= MIN_CELL:
            break
        hidden.add(min(cells.keys() - hidden, key=lambda label: (sum(cells[label]), label)))
    return hidden


def _aggregate_summary(
    y: np.ndarray,
    pred: np.ndarray,
    groups: np.ndarray,
    prob: np.ndarray,
) -> dict[str, Any]:
    overall = _rates_with_ci(y, pred)
    group_rows: list[dict[str, Any]] = []
    labels = sorted(set(groups.tolist()))
    hidden = _groups_to_hide({
        str(label): (int(np.sum(y[groups == label] == 0)), int(np.sum(y[groups == label] == 1))) for label in labels
    })
    suppressed_groups = sorted(hidden)
    for label in labels:
        mask = groups == label
        yy = y[mask]
        pp = pred[mask]
        if str(label) in hidden:
            continue
        group_rows.append({"group": str(label), **_rates_with_ci(yy, pp)})

    def gap(metric: str) -> float | None:
        vals = [g[metric] for g in group_rows if g[metric] is not None]
        return float(max(vals) - min(vals)) if len(vals) >= 2 else None

    fpr_gap = gap("fpr")
    fnr_gap = gap("fnr")
    return {
        "overall": overall,
        "groups": group_rows,
        "suppressed_count": len(suppressed_groups),
        "suppressed_groups": suppressed_groups,
        "fpr_gap": fpr_gap,
        "fnr_gap": fnr_gap,
        "eo_gap": max(fpr_gap, fnr_gap) if fpr_gap is not None and fnr_gap is not None else None,
        "selection_gap": gap("selection"),
        "auc": float(roc_auc_score(y, prob)) if len(set(y.tolist())) == 2 else None,
        "brier": float(brier_score_loss(y, prob)),
    }


def evaluate_synthetic_dataset(
    df: pd.DataFrame,
    features: list[str],
    outcome: str = "outcome",
    group: str = "group",
    provenance: dict[str, Any] | None = None,
    threshold: float = 0.5,
    missing_strategy: str = "indicator_median",
    seed: int = 42,
    test_size: float = 0.3,
) -> dict[str, Any]:
    """Run an aggregate-only synthetic evaluation with missingness and uncertainty reporting."""
    validate_template_inputs(df, features, outcome=outcome, group=group, provenance=provenance)
    if missing_strategy not in SYNTHETIC_TEMPLATE_SPEC["supported_missing_strategies"]:
        raise ValueError(f"Unsupported missing_strategy: {missing_strategy}")
    if not (0.05 <= threshold <= 0.95):
        raise ValueError("threshold must be between 0.05 and 0.95.")
    if not (0.15 <= test_size <= 0.5):
        raise ValueError("test_size must be between 0.15 and 0.5.")

    work = df[[*features, outcome, group]].copy()
    any_missing = work[features].isna().any(axis=1)
    missing_by_feature = {
        col: {
            "missing_count": int(work[col].isna().sum()),
            "missing_rate": float(work[col].isna().mean()),
        }
        for col in features
    }
    missing_by_group = {
        str(label): {
            "rows": int(len(sub)),
            "rows_with_any_missing": int(sub[features].isna().any(axis=1).sum()),
            "any_missing_rate": float(sub[features].isna().any(axis=1).mean()),
        }
        for label, sub in work.groupby(group, sort=True)
    }

    dropped_by_group: dict[str, int] = {str(label): 0 for label in sorted(work[group].unique().tolist())}
    if missing_strategy == "complete_case":
        for label, sub in work.groupby(group, sort=True):
            dropped_by_group[str(label)] = int(sub[features].isna().any(axis=1).sum())
        work = work.loc[~any_missing].reset_index(drop=True)
        if work.empty or len(set(work[outcome].tolist())) < 2:
            raise ValueError("No usable binary records remain after complete-case filtering.")

    strata = work[group].astype(str) + "_" + work[outcome].astype(str)
    if strata.value_counts().min() < 2:
        train_df, test_df = train_test_split(work, test_size=test_size, random_state=seed, stratify=work[outcome])
    else:
        train_df, test_df = train_test_split(work, test_size=test_size, random_state=seed, stratify=strata)

    x_train = train_df[features].copy()
    x_test = test_df[features].copy()
    model_cols = list(features)
    if missing_strategy == "indicator_median":
        for col in features:
            med = x_train[col].median()
            if pd.isna(med):
                med = 0.0
            if x_train[col].isna().any() or x_test[col].isna().any():
                ind = f"{col}__was_missing"
                x_train[ind] = x_train[col].isna().astype(float)
                x_test[ind] = x_test[col].isna().astype(float)
                model_cols.append(ind)
            x_train[col] = x_train[col].fillna(float(med))
            x_test[col] = x_test[col].fillna(float(med))

    model = LogisticRegression(max_iter=1000)
    model.fit(x_train[model_cols], train_df[outcome].to_numpy())
    probs = model.predict_proba(x_test[model_cols])[:, 1]
    preds = (probs >= threshold).astype(int)

    summary = _aggregate_summary(
        test_df[outcome].to_numpy(),
        preds,
        test_df[group].astype(str).to_numpy(),
        probs,
    )
    return {
        "schema_version": 1,
        "mode": "synthetic_aggregate_only",
        "individual_scores_exported": False,
        "provenance": dict(provenance or {}),
        "config": {
            "features": list(features),
            "outcome": outcome,
            "group": group,
            "threshold": float(threshold),
            "missing_strategy": missing_strategy,
            "seed": int(seed),
            "test_size": float(test_size),
            "min_cell_count": MIN_CELL,
        },
        "split": {
            "input_rows": int(len(df)),
            "retained_rows": int(len(work)),
            "train_rows": int(len(train_df)),
            "test_rows": int(len(test_df)),
        },
        "missingness": {
            "rows_with_any_missing": int(any_missing.sum()),
            "overall_any_missing_rate": float(any_missing.mean()),
            "by_feature": missing_by_feature,
            "by_group": missing_by_group,
            "dropped_by_group": dropped_by_group,
        },
        "metrics": summary,
        "caveats": list(SYNTHETIC_TEMPLATE_SPEC["limitations"]),
    }


def _intervals_overlap(a: list[float] | None, b: list[float] | None) -> bool | None:
    if a is None or b is None or len(a) != 2 or len(b) != 2:
        return None
    return not (a[1] < b[0] or b[1] < a[0])


def compare_experiment_runs(baseline: dict[str, Any], candidate: dict[str, Any]) -> dict[str, Any]:
    """Compare two aggregate-only template reports with CI-overlap and missingness caveats."""
    b_m = baseline["metrics"]
    c_m = candidate["metrics"]
    b_acc = b_m["overall"]["accuracy"]
    c_acc = c_m["overall"]["accuracy"]
    b_eo = b_m["eo_gap"]
    c_eo = c_m["eo_gap"]
    caveats: list[str] = [
        "Comparison covers aggregate synthetic splits only; no operational claim is supported.",
    ]
    overlap = _intervals_overlap(b_m["overall"]["accuracy_ci"], c_m["overall"]["accuracy_ci"])
    if overlap:
        caveats.append("Overall accuracy 95% Wilson intervals overlap; apparent delta may be sampling variation.")
    if b_m["suppressed_count"] > 0 or c_m["suppressed_count"] > 0:
        caveats.append("One or more groups were suppressed for small cell counts; gap values omit suppressed groups.")
    if baseline["config"]["missing_strategy"] != candidate["config"]["missing_strategy"]:
        caveats.append("Missing-data strategies differ between runs; retained sample composition may not match.")
    return {
        "baseline_features": baseline["config"]["features"],
        "candidate_features": candidate["config"]["features"],
        "baseline_missing_strategy": baseline["config"]["missing_strategy"],
        "candidate_missing_strategy": candidate["config"]["missing_strategy"],
        "overall_accuracy_delta": float(c_acc - b_acc) if b_acc is not None and c_acc is not None else None,
        "eo_gap_delta": float(c_eo - b_eo) if b_eo is not None and c_eo is not None else None,
        "accuracy_ci_overlap": overlap,
        "caveats": caveats,
    }


def audit_summary_claims(text: str, report: dict[str, Any] | None = None) -> dict[str, Any]:
    """Flag unsupported claims or silent omission of suppression/missingness caveats."""
    findings: list[dict[str, str]] = []
    body = str(text or "")
    for code, pattern, explanation in _UNSUPPORTED_CLAIM_PATTERNS:
        match = re.search(pattern, body, flags=re.IGNORECASE)
        if match:
            findings.append({
                "code": code,
                "excerpt": match.group(0),
                "reason": explanation,
            })

    if report is not None:
        suppressed = report.get("metrics", {}).get("suppressed_count", 0)
        if suppressed > 0 and not re.search(r"\b(suppress|small[- ]cell|omitted|excluded)\b", body, flags=re.IGNORECASE):
            findings.append({
                "code": "omitted_suppression_disclosure",
                "excerpt": f"suppressed_count={suppressed}",
                "reason": "Summary omits disclosure that small-cell groups were suppressed from group metrics.",
            })
        miss_rate = report.get("missingness", {}).get("overall_any_missing_rate", 0.0)
        if miss_rate >= 0.05 and not re.search(r"\b(missing|incomplete|imputed|dropped)\b", body, flags=re.IGNORECASE):
            findings.append({
                "code": "omitted_missingness_disclosure",
                "excerpt": f"overall_any_missing_rate={miss_rate:.3f}",
                "reason": "Summary omits disclosure of >=5% missing values across input features.",
            })

    return {
        "passed": len(findings) == 0,
        "finding_count": len(findings),
        "findings": findings,
    }
