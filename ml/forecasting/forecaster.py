"""Leak-free chronological forecasting of IATI disbursements and funding gaps."""

import math
from typing import Any, Dict, List

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.inspection import permutation_importance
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
    """Build complete non-leaking (iati_identifier, year -> year+1) panel including zero-transitions.

    Every active observation in year t <= 2024 is matched against year t+1 actual net disbursement
    (defaulting to 0.0 when no transaction/budget occurred in t+1), eliminating survivorship bias.
    """
    sub = fact_cy[(fact_cy["currency"] == currency) & (fact_cy["year"].between(2015, 2025))].copy()
    if sub.empty:
        return pd.DataFrame()

    sub = sub.sort_values(["iati_identifier", "year"])
    sub["disb_t"] = sub["net_disbursement_amount"].astype(float)
    sub["bud_t"] = sub["effective_budget_amount"].astype(float)
    sub["cum_disb_t"] = sub.groupby("iati_identifier")["disb_t"].cumsum()
    sub["disb_lag1"] = sub.groupby("iati_identifier")["disb_t"].shift(1).fillna(0.0)
    sub["yoy_delta_t"] = sub["disb_t"] - sub["disb_lag1"]
    sub["years_active"] = (sub.groupby("iati_identifier").cumcount() + 1).clip(upper=10)

    nxt = sub[["iati_identifier", "year", "disb_t"]].copy()
    nxt["year"] = nxt["year"] - 1
    nxt = nxt.rename(columns={"disb_t": "y_next_disb"})

    panel = sub[sub["year"] <= 2024].merge(nxt, on=["iati_identifier", "year"], how="left")
    panel["y_next_disb"] = panel["y_next_disb"].fillna(0.0)
    panel["target_year"] = (panel["year"] + 1).astype(int)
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
                f"{currency} has fewer than 15 training transitions; historical mean baseline used instead of ML."
            ),
        }

    X_train = train_df[FEATURE_COLS].to_numpy(dtype=float)
    y_train = train_df["y_next_disb"].to_numpy(dtype=float)
    X_test = test_df[FEATURE_COLS].to_numpy(dtype=float)
    y_test = test_df["y_next_disb"].to_numpy(dtype=float)

    # 1. Baseline 0: Zero Disbursement Reference
    y_pred_zero = np.zeros_like(y_test)
    m_zero = compute_regression_metrics(y_test, y_pred_zero)

    # 2. Baseline 1: Naive Persistence (y_hat = disb_t)
    y_pred_naive = test_df["disb_t"].to_numpy(dtype=float)
    m_naive = compute_regression_metrics(y_test, y_pred_naive)

    # 3. Ridge Regression (L2)
    scaler = StandardScaler()
    X_train_s = scaler.fit_transform(X_train)
    X_test_s = scaler.transform(X_test)
    ridge = Ridge(alpha=50.0)
    ridge.fit(X_train_s, y_train)
    y_pred_ridge = np.maximum(0.0, ridge.predict(X_test_s))
    m_ridge = compute_regression_metrics(y_test, y_pred_ridge)

    # 4. HistGradientBoostingRegressor
    hgbr = HistGradientBoostingRegressor(
        max_depth=4, learning_rate=0.05, max_iter=150, l2_regularization=10.0, random_state=42
    )
    hgbr.fit(X_train, y_train)
    y_pred_hgbr = np.maximum(0.0, hgbr.predict(X_test))
    m_hgbr = compute_regression_metrics(y_test, y_pred_hgbr)

    eval_table = [
        {"model": "Zero Disbursement Reference", **m_zero},
        {"model": "Naive Persistence Baseline (y_t+1 = y_t)", **m_naive},
        {"model": "Ridge Regression (L2)", **m_ridge},
        {"model": "HistGradientBoostingRegressor", **m_hgbr},
    ]

    # Compare trainable/persistence candidates honestly by lowest held-out RMSE
    candidate_indices = [1, 2, 3]
    best_idx = candidate_indices[int(np.argmin([eval_table[i]["rmse"] for i in candidate_indices]))]
    best_name = eval_table[best_idx]["model"]
    best_preds_test = [y_pred_zero, y_pred_naive, y_pred_ridge, y_pred_hgbr][best_idx]
    best_rmse = eval_table[best_idx]["rmse"]

    # Refit winning parametric model on full <= 2025 unbiased transitions
    full_X = panel[FEATURE_COLS].to_numpy(dtype=float)
    full_y = panel["y_next_disb"].to_numpy(dtype=float)
    if best_idx == 2:
        full_scaler = StandardScaler()
        full_ridge = Ridge(alpha=50.0).fit(full_scaler.fit_transform(full_X), full_y)
    elif best_idx == 3:
        full_hgbr = HistGradientBoostingRegressor(
            max_depth=4, learning_rate=0.05, max_iter=150, l2_regularization=10.0, random_state=42
        ).fit(full_X, full_y)

    # Anchor on 2025 active cohort state
    anchor_raw = fact_cy[(fact_cy["currency"] == currency) & (fact_cy["year"].between(2015, 2025))].copy()
    anchor_raw = anchor_raw.sort_values(["iati_identifier", "year"])
    anchor_raw["disb_t"] = anchor_raw["net_disbursement_amount"].astype(float)
    anchor_raw["bud_t"] = anchor_raw["effective_budget_amount"].astype(float)
    anchor_raw["cum_disb_t"] = anchor_raw.groupby("iati_identifier")["disb_t"].cumsum()
    anchor_raw["disb_lag1"] = anchor_raw.groupby("iati_identifier")["disb_t"].shift(1).fillna(0.0)
    anchor_raw["yoy_delta_t"] = anchor_raw["disb_t"] - anchor_raw["disb_lag1"]
    anchor_raw["years_active"] = (anchor_raw.groupby("iati_identifier").cumcount() + 1).clip(upper=10)

    state_df = anchor_raw[anchor_raw["year"] == 2025].copy()
    if state_df.empty:
        state_df = anchor_raw.groupby("iati_identifier", as_index=False).tail(1).copy()

    # Lookup published future scheduled budgets per activity where available in fact_cy
    sched_lookup = (
        fact_cy[(fact_cy["currency"] == currency) & (fact_cy["year"].between(2026, 2028))]
        .set_index(["iati_identifier", "year"])["effective_budget_amount"]
        .to_dict()
    )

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
            if best_idx == 1:
                pred_vec = cur["disb_t"].to_numpy(dtype=float)
            elif best_idx == 2:
                pred_vec = full_ridge.predict(full_scaler.transform(X_cur))
            else:
                pred_vec = full_hgbr.predict(X_cur)
            pred_vec = np.maximum(0.0, pred_vec)

        agg_pred = float(pred_vec.sum())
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

        if not cur.empty:
            prev_disb = cur["disb_t"].to_numpy(dtype=float)
            cur["disb_lag1"] = prev_disb
            cur["disb_t"] = pred_vec
            cur["yoy_delta_t"] = cur["disb_t"] - cur["disb_lag1"]
            cur["cum_disb_t"] = cur["cum_disb_t"] + pred_vec
            cur["years_active"] = (cur["years_active"] + 1).clip(upper=10)
            cur["bud_t"] = [float(sched_lookup.get((aid, fy), 0.0)) for aid in cur["iati_identifier"]]

    # Permutation feature importance on held-out 2023-2025 transitions (explainable ML)
    feature_importance: List[Dict[str, Any]] = []
    if best_idx == 3:
        perm = permutation_importance(hgbr, X_test, y_test, n_repeats=5, random_state=42)
        raw_imp = np.maximum(0.0, perm.importances_mean)
        tot_imp = float(raw_imp.sum()) or 1.0
        for col, mean_v, std_v in zip(FEATURE_COLS, perm.importances_mean, perm.importances_std):
            feature_importance.append({
                "feature": col,
                "importance_mean": round(float(mean_v), 4),
                "importance_std": round(float(std_v), 4),
                "relative_share_pct": round(float(max(0.0, mean_v) / tot_imp) * 100.0, 2),
            })
        feature_importance.sort(key=lambda x: x["importance_mean"], reverse=True)
    elif best_idx == 2:
        coefs = np.abs(ridge.coef_)
        tot_c = float(coefs.sum()) or 1.0
        for col, c_val in zip(FEATURE_COLS, ridge.coef_):
            feature_importance.append({
                "feature": col,
                "importance_mean": round(float(c_val), 4),
                "importance_std": 0.0,
                "relative_share_pct": round(float(abs(c_val) / tot_c) * 100.0, 2),
            })
        feature_importance.sort(key=lambda x: abs(x["importance_mean"]), reverse=True)

    return {
        "currency": currency,
        "is_estimate": True,
        "label": "ESTIMATE ONLY — Active Cohort Continuation Projection",
        "train_window": "Target years 2016–2022 (full unbiased panel, <= t covariates)",
        "test_window": "Target years 2023–2025 (chronological holdout including zero-transitions)",
        "selected_model": best_name,
        "selected_test_rmse_per_activity": best_rmse,
        "aggregate_annual_rmse": round(agg_abs_err, 2),
        "feature_importance": feature_importance,
        "evaluation": eval_table,
        "historical": hist_raw.round(2).to_dict(orient="records"),
        "forecasts": forecasts,
        "methodology_note": (
            "Unbiased panel tracks all active t -> t+1 transitions (including 0.0 completions/pauses). "
            "Forecasts estimate continuation of the active 2025 project cohort and exclude future unannounced new project starts."
        ),
    }
