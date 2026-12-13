"""Leak-free chronological forecasting of IATI disbursements and funding gaps."""

import math
from typing import Any, Dict, List

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler

from ml.evaluation.metrics import compute_regression_metrics

FEATURE_COLS = [
    "disb_t",
    "disb_lag1",
    "bud_t",
    "cum_disb_t",
    "yoy_delta_t",
    "years_active",
]


def _build_activity_year_panel(fact_cy: pd.DataFrame, currency: str) -> pd.DataFrame:
    """Create dense (iati_identifier, year) panel up to 2025 with zero future leakage."""
    sub = fact_cy[(fact_cy["currency"] == currency) & (fact_cy["year"].between(2015, 2025))].copy()
    if sub.empty:
        return pd.DataFrame()

    sub = sub.sort_values(["iati_identifier", "year"])
    sub["disb_t"] = sub["net_disbursement_amount"].astype(float)
    sub["bud_t"] = sub["effective_budget_amount"].astype(float)
    sub["cum_disb_t"] = sub.groupby("iati_identifier")["disb_t"].cumsum()
    sub["disb_lag1"] = sub.groupby("iati_identifier")["disb_t"].shift(1).fillna(0.0)
    sub["yoy_delta_t"] = sub["disb_t"] - sub["disb_lag1"]
    sub["years_active"] = sub.groupby("iati_identifier").cumcount() + 1

    # Target: disbursement in strictly next observed year (t + 1)
    sub["next_year"] = sub.groupby("iati_identifier")["year"].shift(-1)
    sub["y_next_disb"] = sub.groupby("iati_identifier")["disb_t"].shift(-1)
    panel = sub[(sub["next_year"] == sub["year"] + 1) & sub["y_next_disb"].notna()].copy()
    panel["target_year"] = panel["next_year"].astype(int)
    return panel


def forecast_currency_disbursements(
    fact_cy: pd.DataFrame,
    currency: str = "USD",
    horizon_years: int = 3,
) -> Dict[str, Any]:
    """Train strictly on target_year <= 2022, evaluate on 2023-2025, forecast 2026..2028 as estimates."""
    hist_raw = (
        fact_cy[(fact_cy["currency"] == currency) & (fact_cy["year"].between(2015, 2026))]
        .groupby("year", as_index=False)
        .agg(
            active_projects=("iati_identifier", "nunique"),
            scheduled_budget=("effective_budget_amount", "sum"),
            actual_net_disbursement=("net_disbursement_amount", "sum"),
        )
        .sort_values("year")
    )
    future_budgets = (
        fact_cy[(fact_cy["currency"] == currency) & (fact_cy["year"].between(2026, 2028))]
        .groupby("year", as_index=False)["effective_budget_amount"]
        .sum()
        .set_index("year")["effective_budget_amount"]
        .to_dict()
    )

    panel = _build_activity_year_panel(fact_cy, currency)
    train_df = panel[panel["target_year"] <= 2022] if not panel.empty else pd.DataFrame()
    test_df = panel[panel["target_year"].between(2023, 2025)] if not panel.empty else pd.DataFrame()

    if len(train_df) < 15 or len(test_df) < 5:
        # Honest fallback for sparse currencies
        last_actual = (
            float(hist_raw[hist_raw["year"] <= 2025]["actual_net_disbursement"].mean())
            if not hist_raw[hist_raw["year"] <= 2025].empty
            else 0.0
        )
        std_actual = (
            float(hist_raw[hist_raw["year"] <= 2025]["actual_net_disbursement"].std(ddof=1))
            if len(hist_raw[hist_raw["year"] <= 2025]) > 1
            else abs(last_actual) * 0.25
        )
        forecasts = []
        for offset in range(1, horizon_years + 1):
            fy = 2025 + offset
            sched_b = float(future_budgets.get(fy, 0.0))
            half_w = 1.645 * (std_actual if not math.isnan(std_actual) else 0.0)
            forecasts.append({
                "year": fy,
                "is_estimate": True,
                "model_used": "Historical Mean Baseline (Insufficient ML Sample)",
                "predicted_disbursement": round(last_actual, 2),
                "ci_90_lower": round(max(0.0, last_actual - half_w), 2),
                "ci_90_upper": round(last_actual + half_w, 2),
                "scheduled_budget": round(sched_b, 2),
                "estimated_funding_gap": round(sched_b - last_actual, 2),
            })
        return {
            "currency": currency,
            "is_estimate": True,
            "label": "ESTIMATE ONLY — Sparse currency fallback",
            "train_window": "N/A",
            "test_window": "N/A",
            "selected_model": "Historical Mean Baseline",
            "evaluation": [],
            "historical": hist_raw.round(2).to_dict(orient="records"),
            "forecasts": forecasts,
            "methodology_note": (
                f"{currency} has fewer than 15 sequential training pairs; statistical historical mean "
                "baseline used instead of ML to prevent overfitting."
            ),
        }

    X_train = train_df[FEATURE_COLS].to_numpy(dtype=float)
    y_train = train_df["y_next_disb"].to_numpy(dtype=float)
    X_test = test_df[FEATURE_COLS].to_numpy(dtype=float)
    y_test = test_df["y_next_disb"].to_numpy(dtype=float)

    # 1. Baseline: Naive Persistence (predict next year == disb_t)
    y_pred_naive = test_df["disb_t"].to_numpy(dtype=float)
    m_naive = compute_regression_metrics(y_test, y_pred_naive)

    # 2. Ridge Regression
    scaler = StandardScaler()
    X_train_s = scaler.fit_transform(X_train)
    X_test_s = scaler.transform(X_test)
    ridge = Ridge(alpha=10.0)
    ridge.fit(X_train_s, y_train)
    y_pred_ridge = ridge.predict(X_test_s)
    m_ridge = compute_regression_metrics(y_test, y_pred_ridge)

    # 3. HistGradientBoostingRegressor
    hgbr = HistGradientBoostingRegressor(
        max_depth=4, learning_rate=0.06, max_iter=150, l2_regularization=5.0, random_state=42
    )
    hgbr.fit(X_train, y_train)
    y_pred_hgbr = hgbr.predict(X_test)
    m_hgbr = compute_regression_metrics(y_test, y_pred_hgbr)

    eval_table = [
        {"model": "Naive Persistence Baseline (y_t+1 = y_t)", **m_naive},
        {"model": "Ridge Regression (L2)", **m_ridge},
        {"model": "HistGradientBoostingRegressor", **m_hgbr},
    ]

    # Select lowest held-out RMSE honestly
    best_idx = int(np.argmin([m_naive["rmse"], m_ridge["rmse"], m_hgbr["rmse"]]))
    best_name = eval_table[best_idx]["model"]
    best_preds_test = [y_pred_naive, y_pred_ridge, y_pred_hgbr][best_idx]
    best_rmse = eval_table[best_idx]["rmse"]

    # Refit winning parametric model on full <= 2025 panel strictly before forecasting >= 2026
    full_X = panel[FEATURE_COLS].to_numpy(dtype=float)
    full_y = panel["y_next_disb"].to_numpy(dtype=float)
    if best_idx == 1:
        full_scaler = StandardScaler()
        full_ridge = Ridge(alpha=10.0).fit(full_scaler.fit_transform(full_X), full_y)
    elif best_idx == 2:
        full_hgbr = HistGradientBoostingRegressor(
            max_depth=4, learning_rate=0.06, max_iter=150, l2_regularization=5.0, random_state=42
        ).fit(full_X, full_y)

    # Build anchor cohort at year == 2025 (most recent completed historical year)
    anchor_raw = fact_cy[(fact_cy["currency"] == currency) & (fact_cy["year"].between(2015, 2025))].copy()
    anchor_raw = anchor_raw.sort_values(["iati_identifier", "year"])
    anchor_raw["disb_t"] = anchor_raw["net_disbursement_amount"].astype(float)
    anchor_raw["bud_t"] = anchor_raw["effective_budget_amount"].astype(float)
    anchor_raw["cum_disb_t"] = anchor_raw.groupby("iati_identifier")["disb_t"].cumsum()
    anchor_raw["disb_lag1"] = anchor_raw.groupby("iati_identifier")["disb_t"].shift(1).fillna(0.0)
    anchor_raw["yoy_delta_t"] = anchor_raw["disb_t"] - anchor_raw["disb_lag1"]
    anchor_raw["years_active"] = anchor_raw.groupby("iati_identifier").cumcount() + 1

    state_df = anchor_raw[anchor_raw["year"] == 2025].copy()
    if state_df.empty:
        # Use latest available year per activity <= 2025
        state_df = anchor_raw.groupby("iati_identifier", as_index=False).tail(1).copy()

    # Estimate aggregate macro uncertainty from annual sum errors in held-out test years (2023-2025)
    test_eval_df = test_df[["target_year"]].copy()
    test_eval_df["y_true"] = y_test
    test_eval_df["y_pred"] = best_preds_test
    annual_test_err = test_eval_df.groupby("target_year")[["y_true", "y_pred"]].sum()
    agg_abs_err = float(np.sqrt(np.mean((annual_test_err["y_true"] - annual_test_err["y_pred"]) ** 2)))

    forecasts: List[Dict[str, Any]] = []
    cur = state_df.copy()
    for step in range(1, horizon_years + 1):
        fy = 2025 + step
        if cur.empty:
            pred_vec = np.zeros(0)
        else:
            X_cur = cur[FEATURE_COLS].to_numpy(dtype=float)
            if best_idx == 0:
                pred_vec = cur["disb_t"].to_numpy(dtype=float)
            elif best_idx == 1:
                pred_vec = full_ridge.predict(full_scaler.transform(X_cur))
            else:
                pred_vec = full_hgbr.predict(X_cur)
            pred_vec = np.maximum(0.0, pred_vec)

        agg_pred = float(pred_vec.sum())
        # Widen interval with horizon sqrt(step)
        half_width = 1.645 * agg_abs_err * math.sqrt(step)
        sched_b = float(future_budgets.get(fy, 0.0))

        forecasts.append({
            "year": fy,
            "is_estimate": True,
            "model_used": best_name,
            "predicted_disbursement": round(agg_pred, 2),
            "ci_90_lower": round(max(0.0, agg_pred - half_width), 2),
            "ci_90_upper": round(agg_pred + half_width, 2),
            "scheduled_budget": round(sched_b, 2),
            "estimated_funding_gap": round(sched_b - agg_pred, 2),
        })

        # Roll forward lagged state iteratively without leakage
        if not cur.empty:
            prev_disb = cur["disb_t"].to_numpy(dtype=float)
            cur["disb_lag1"] = prev_disb
            cur["disb_t"] = pred_vec
            cur["yoy_delta_t"] = cur["disb_t"] - cur["disb_lag1"]
            cur["cum_disb_t"] = cur["cum_disb_t"] + pred_vec
            cur["years_active"] = cur["years_active"] + 1
            cur["bud_t"] = 0.0  # forward step unknown at t beyond published schedules

    return {
        "currency": currency,
        "is_estimate": True,
        "label": "ESTIMATE ONLY — Out-of-sample chronological model projection",
        "train_window": "Target years 2016–2022 (strictly <= t covariates)",
        "test_window": "Target years 2023–2025 (chronological holdout)",
        "selected_model": best_name,
        "selected_test_rmse_per_activity": best_rmse,
        "aggregate_annual_rmse": round(agg_abs_err, 2),
        "evaluation": eval_table,
        "historical": hist_raw.round(2).to_dict(orient="records"),
        "forecasts": forecasts,
        "methodology_note": (
            "Chronological activity-year panel split prevents data leakage: only covariates observed up to year t "
            "(disb_t, disb_{t-1}, bud_t, cum_disb_t) predict year t+1. All projections for 2026–2028 are statistical "
            "estimates with 90% empirical holdout uncertainty intervals."
        ),
    }
