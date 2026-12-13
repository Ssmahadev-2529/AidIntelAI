"""Unsupervised anomaly detection over authentic IATI financial profiles (per-currency)."""

from typing import Any, Dict, List

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import RobustScaler


def detect_currency_anomalies(
    act_summary: pd.DataFrame,
    clean_budgets: pd.DataFrame,
    currency: str = "USD",
    top_n: int = 25,
) -> Dict[str, Any]:
    """Detect activity- and donor-level financial anomalies in a single currency."""
    df = act_summary[act_summary["currency"] == currency].copy()
    if df.empty:
        return {
            "currency": currency,
            "method": "None (No records)",
            "total_evaluated": 0,
            "flagged_count": 0,
            "flagged_share_pct": 0.0,
            "anomalies": [],
            "unusual_donors": [],
            "disclaimer": "Statistical outliers indicate unusual reporting scale, revisions, or reversals — never fraud or corruption.",
        }

    # Compute per-activity original vs revised budget shifts within selected currency (vectorized)
    b_ccy = clean_budgets[clean_budgets["effective_currency"] == currency]
    if not b_ccy.empty:
        b_tmp = pd.DataFrame({
            "iati_identifier": b_ccy["iati_identifier"],
            "orig_part": np.where(b_ccy["budget_type"] == "1", b_ccy["budget_value_num"].astype(float), 0.0),
            "rev_part": np.where(b_ccy["budget_type"] == "2", b_ccy["budget_value_num"].astype(float), 0.0),
        })
        rev_agg = b_tmp.groupby("iati_identifier", as_index=False).agg(
            orig_sum=("orig_part", "sum"),
            rev_sum=("rev_part", "sum"),
        )
        df = df.merge(rev_agg, on="iati_identifier", how="left")
    else:
        df["orig_sum"] = 0.0
        df["rev_sum"] = 0.0

    df["orig_sum"] = df["orig_sum"].fillna(0.0)
    df["rev_sum"] = df["rev_sum"].fillna(0.0)
    df["revision_ratio"] = np.where(
        (df["orig_sum"] > 0) & (df["rev_sum"] > 0),
        np.abs(df["rev_sum"] - df["orig_sum"]) / df["orig_sum"],
        0.0,
    )
    df["reversal_ratio"] = np.where(
        df["gross_disbursement_2015_2026"] > 0,
        np.abs(df["reversal_amount_2015_2026"]) / df["gross_disbursement_2015_2026"],
        0.0,
    )

    df["log_budget"] = np.log1p(np.maximum(df["aligned_budget_2015_2026"].fillna(0.0), 0.0))
    df["log_disb"] = np.log1p(np.maximum(df["net_disbursement_2015_2026"].fillna(0.0), 0.0))
    df["abs_gap_log"] = np.log1p(np.abs(df["aligned_funding_gap"].fillna(0.0)))
    df["util_clipped"] = df["aligned_utilization_pct"].fillna(0.0).clip(-100.0, 1000.0)

    feat_cols = ["log_budget", "log_disb", "abs_gap_log", "util_clipped", "revision_ratio", "reversal_ratio"]
    X = df[feat_cols].to_numpy(dtype=float)

    if len(df) >= 20:
        scaler = RobustScaler()
        X_scaled = scaler.fit_transform(X)
        iso = IsolationForest(n_estimators=150, contamination=0.05, random_state=42)
        preds = iso.fit_predict(X_scaled)
        # decision_function: lower => more anomalous; invert to 0..1 anomaly score
        raw_scores = -iso.decision_function(X_scaled)
        min_s, max_s = float(raw_scores.min()), float(raw_scores.max())
        norm_scores = (raw_scores - min_s) / (max_s - min_s) if max_s > min_s else np.zeros_like(raw_scores)
        df["is_anomaly"] = preds == -1
        df["anomaly_score"] = np.round(norm_scores, 4)
        z_mat = np.abs(X_scaled)
        method = "IsolationForest (RobustScaler, contamination=0.05)"
    else:
        med = np.median(X, axis=0)
        mad = np.median(np.abs(X - med), axis=0) + 1e-6
        z_mat = np.abs(X - med) / mad
        z = np.max(z_mat, axis=1)
        df["is_anomaly"] = z > 3.5
        df["anomaly_score"] = np.round(np.clip(z / (z.max() + 1e-6), 0.0, 1.0), 4)
        method = "MAD Robust Z-Score Fallback (small sample < 20)"

    # Capture top standardized feature deviations per activity for local explainability
    df["top_feature_drivers"] = [
        [
            {"feature": feat_cols[idx], "robust_abs_z": round(float(row_z[idx]), 2)}
            for idx in np.argsort(-row_z)[:3]
        ]
        for row_z in z_mat
    ]

    def _reasons(row: pd.Series) -> List[str]:
        tags: List[str] = []
        if row["revision_ratio"] >= 0.5:
            tags.append(f"Large budget revision ({row['revision_ratio']*100:.1f}%)")
        if row["reversal_ratio"] >= 0.1 or row["net_disbursement_2015_2026"] < 0:
            tags.append("Significant negative transaction reversal")
        if row["comparability_status"] == "UNBUDGETED_TRANSACTION_ACTIVITY" and abs(row["net_disbursement_2015_2026"]) > 0:
            tags.append("Unbudgeted disbursement flow")
        if pd.notna(row["aligned_utilization_pct"]) and (row["aligned_utilization_pct"] > 200 or row["aligned_utilization_pct"] < 5):
            tags.append(f"Extreme utilization ({row['aligned_utilization_pct']:.1f}%)")
        if abs(row["aligned_funding_gap"] or 0.0) > 1e8:
            tags.append("Large funding gap magnitude")
        return tags or ["Multivariate feature outlier"]

    flagged = df[df["is_anomaly"]].sort_values("anomaly_score", ascending=False).copy()
    flagged["reasons"] = flagged.apply(_reasons, axis=1)

    df["is_anomaly_int"] = df["is_anomaly"].astype(int)
    df["flagged_disb_part"] = np.where(df["is_anomaly"], df["net_disbursement_2015_2026"].astype(float), 0.0)
    donor_summary = (
        df.groupby(["reporting_org_ref", "reporting_org_name"], dropna=False, as_index=False)
        .agg(
            total_activities=("iati_identifier", "nunique"),
            flagged_activities=("is_anomaly_int", "sum"),
            flagged_disbursement=("flagged_disb_part", "sum"),
            avg_anomaly_score=("anomaly_score", "mean"),
        )
    )
    donor_summary["flagged_rate_pct"] = (
        (donor_summary["flagged_activities"] / donor_summary["total_activities"]) * 100.0
    ).round(2)
    donor_summary["avg_anomaly_score"] = donor_summary["avg_anomaly_score"].round(4)
    donor_summary["flagged_disbursement"] = donor_summary["flagged_disbursement"].round(2)
    donor_summary = donor_summary[donor_summary["flagged_activities"] > 0].sort_values(
        ["flagged_activities", "avg_anomaly_score"], ascending=False
    )

    top_rows = flagged.head(top_n)[
        [
            "iati_identifier",
            "title_narrative",
            "reporting_org_name",
            "comparability_status",
            "aligned_budget_2015_2026",
            "net_disbursement_2015_2026",
            "aligned_funding_gap",
            "aligned_utilization_pct",
            "revision_ratio",
            "reversal_ratio",
            "anomaly_score",
            "reasons",
            "top_feature_drivers",
        ]
    ].copy()
    for c in ["aligned_budget_2015_2026", "net_disbursement_2015_2026", "aligned_funding_gap", "aligned_utilization_pct"]:
        top_rows[c] = top_rows[c].round(2)

    return {
        "currency": currency,
        "method": method,
        "total_evaluated": int(len(df)),
        "flagged_count": int(len(flagged)),
        "flagged_share_pct": round((len(flagged) / len(df)) * 100.0, 2),
        "anomalies": top_rows.to_dict(orient="records"),
        "unusual_donors": donor_summary.head(15).to_dict(orient="records"),
        "disclaimer": (
            "Anomaly flags measure statistical distance in reporting size, budget revisions, reversals, "
            "or utilization ratios. Outliers require domain review and never imply fraud or misuse."
        ),
    }
