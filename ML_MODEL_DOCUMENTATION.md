# AIDINTEL Machine Learning Model Documentation

## 1. Anomaly Detection (`ml/anomaly_detection/detector.py`)
- **Algorithm**: Unsupervised `IsolationForest` (`n_estimators=150`, `contamination=0.05`, `random_state=42`) paired with `RobustScaler` per isolated currency (`MAD` robust z-score fallback when sample size `< 20`).
- **Input Features (Per Activity-Currency)**:
  - `log1p(aligned_budget_2015_2026)`
  - `log1p(net_disbursement_2015_2026)`
  - `log1p(|aligned_funding_gap|)`
  - `aligned_utilization_pct` (clipped to `[-100, 1000]`)
  - `revision_ratio`: `|revised - original| / original` where `original > 0`
  - `reversal_ratio`: `|reversal_amount| / gross_disbursement`
- **Verified USD Result (`n = 5,246`)**: `263` activities flagged (`5.01%`), top driver profile: `44000-P160408` (`top_feature_drivers`: `abs_gap_log` robust |z|=19.86, `util_clipped` robust |z|=10.0, `log_disb` robust |z|=1.0).
- **Epistemic Disclaimer**: Outliers represent statistical distance in scale, revisions, reversals, or utilization—never evidence of fraud or fund misuse.

## 2. Chronological Funding Forecasting (`ml/forecasting/forecaster.py`)
- **Anti-Leakage Design**: Dense activity-year panel built from strictly historical years `2015–2025`. Features at time `t` (`disb_t`, `disb_lag1`, `bud_t`, `cum_disb_t`, `yoy_delta_t`, `years_active`) predict strictly next-year disbursement `disb_{t+1}`:
  - **Train Window**: Target years `2016–2022`
  - **Holdout Test Window**: Target years `2023–2025` (`1,643` USD activity-year pairs)
- **Verified USD Chronological Holdout Benchmark (`n = 1,643`)**:

| Model | Test MAE (USD) | Test RMSE (USD) | Out-of-Sample R² |
|---|---:|---:|---:|
| Naive Persistence Baseline (`y_t+1 = y_t`) | `$7,505,977.26` | `$44,068,542.07` | `-2.1444` |
| Ridge Regression (L2) | `$12,831,939.75` | `$28,887,143.10` | `-0.3511` |
| `HistGradientBoostingRegressor` *(Selected)* | `$7,562,430.53` | `$21,846,753.70` | `0.2272` |

- **Sparse-Currency Safeguard**: Currencies with fewer than `15` sequential training pairs or `< 5` test pairs (e.g., `NGN`) automatically fall back to Historical Mean Baseline.
- **Explainable ML (XAI)**: `HistGradientBoostingRegressor` computes `sklearn.inspection.permutation_importance` (`n_repeats=5`, `random_state=42`) on the held-out `2023–2025` transitions (`disb_t` ~51.53%, `disb_lag1` ~32.92%, `cum_disb_t` ~13.97%, `years_active` ~1.58%).
- **Uncertainty Estimates**: Future projections (`2026–2028`) carry `±1.645 * aggregate_annual_rmse * sqrt(step)` 90% empirical intervals and are explicitly marked **ESTIMATE ONLY**.

## 3. Statistical Need-vs-Allocation Validation (`backend/app/services/development_service.py`)
- **Library**: `scipy.stats` (`pearsonr`, `spearmanr`, `linregress`, `f_oneway`, `t`) over `n = 178` WDI-scored active multi-country co-recipients (`excluding India IN anchor` by default).
- **Verified Empirical Statistics (Multi-Country Co-Recipient Cohort)**:
  - **Pearson `r` (Need Index vs. `log1p(Aid/Capita)`)**: `r = 0.0906`, `p = 0.2290` (`R^2 = 0.0082`) — linear association is not statistically significant at `alpha = 0.05`.
  - **Spearman `rho` (Need Index vs. Aid/Capita)**: `rho = 0.4380`, `p < 0.0001` — moderate monotonic rank correlation.
  - **Spearman `rho` (Need Index vs. Aid % GDP)**: `rho = 0.7336`, `p < 0.0001`.
  - **One-Way ANOVA (`log1p(Aid/Capita)` across Need Quartiles)**: `F = 13.1043`, `p < 0.0001`.
  - **One-Way ANOVA (across World Bank Income Levels)**: `F = 4.7046`, `p = 0.0035`.
- **Methodological Guardrail**: Observational cross-country correlation and ANOVA tests never establish causation, and co-recipient flows reflect shares of India-anchored multi-country projects rather than total global ODA.
