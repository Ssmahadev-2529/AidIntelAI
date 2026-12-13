# AIDINTEL Technical Upgrade Report

**Project:** BDA-495 -> AIDINTEL: AI-Powered Global Development Aid Intelligence & Accountability Platform  
**Location:** `D:\Myprojects\BDA495`

## 1. Architecture Summary & Preserved Core
- **Original Raw Datasets Unmodified**: Verified byte lengths and modification timestamps unchanged (`Activity.csv`: 77,130,294 B; `Budgets.csv`: 1,294,652,371 B; `Transactions.csv`: 922,823,608 B).
- **Existing PySpark Pipeline & Streamlit App Preserved**: `src/`, `processed/`, `output/`, `reports/`, and `dashboard/app.py` remain untouched and reproducible.
- **Layered Service Serving**: FastAPI (`backend/app/main.py`) preloads verified Parquet and JSON outputs via `DataStore` (`backend/app/services/data_store.py`) on startup, serving sub-second filtered analytics, Swagger OpenAPI (`/docs`), SQLAlchemy RBAC metadata, ML predictions, incremental CSV ingestion, and CSV/XLSX/PDF report downloads without re-running Spark per request.

## 2. Modules Implemented Across Phases 1–12
1. **FastAPI REST API (`backend/app/api/`)**:
   - `routes_health.py`: `/api/health`
   - `routes_analytics.py`: `/api/currencies`, `/api/overview`, `/api/countries`, `/api/sectors`, `/api/donors`, `/api/budgets`, `/api/disbursements`, `/api/funding-gaps`, `/api/yearly-trends`, `/api/root-causes`, `/api/data-quality`
   - `routes_activities.py`: `/api/activities`, `/api/activities/{activity_id:path}` (supports slash-containing IATI identifiers)
   - `routes_fx.py`: `/api/fx/rates`, `/api/fx/converted-summary`
   - `routes_ml.py`: `/api/ml/anomalies`, `/api/ml/forecast`
   - `routes_ingestion.py`: `/api/ingestion/history`, `/api/ingestion/stage-csv` (Analyst/Admin RBAC)
   - `routes_auth.py`: `/api/auth/register`, `/api/auth/login`, `/api/auth/me`, `/api/auth/users/{username}/role`, `/api/auth/audit-logs`
   - `routes_reports.py`: `/api/reports/catalog`, `/api/reports/export/{report_type}?format=csv|xlsx|pdf`
2. **React + TypeScript + Tailwind Frontend (`frontend/src/`)**:
   - 12 pages: `ExecutiveOverviewPage`, `GlobalMapPage` (React Leaflet + 185 country centroids), `CountryIntelligencePage`, `SectorIntelligencePage`, `DonorIntelligencePage`, `BudgetVsDisbursementPage`, `FundingGapPage`, `RootCauseExplorerPage`, `PredictiveIntelligencePage`, `DataQualityPage`, `ActivityExplorerPage` (modal inspection), `ReportsDownloadsPage`.
   - Global multi-criteria filters (currency, year start/end, country, sector, donor, ID/title search), Dark/Light theme, Native vs. WDI Historical FX USD View toggle, and JWT RBAC Sign-In modal.
3. **Multi-Currency Historical FX (`backend/app/services/fx_service.py`)**:
   - Backed by official World Bank WDI / IMF IFS period-average annual exchange rates (`data/fx_rates_wdi.csv`, indicator `PA.NUS.FCRF`, 531 rows spanning 15 currencies).
   - Missing `(currency, year)` rates (e.g. `XDR`, post-2025 budgets) are never invented or interpolated and are emitted separately in `unconverted_remainders`.
4. **Machine Learning (`ml/`)**:
   - **Anomaly Detection (`ml/anomaly_detection/detector.py`)**: Per-currency `IsolationForest` (`RobustScaler`, `contamination=0.05`) over log-scaled budgets/disbursements/gaps, utilization, budget revision ratios, and negative reversal ratios. On USD (`5,246` records), flags `263` statistical outliers (`5.01%`), highlighting multi-dimensional drivers without alleging misconduct.
   - **Chronological Forecasting (`ml/forecasting/forecaster.py`, `ml/evaluation/metrics.py`)**: Leak-free activity-year panel trained on target years `2016–2022` and evaluated strictly out-of-sample on `2023–2025` (`n = 1,643` USD test pairs).
     - Naive Persistence Baseline: MAE `USD 7,505,977.26`, RMSE `USD 44,068,542.07`, R² `-2.1444`
     - Ridge Regression (L2): MAE `USD 12,831,939.75`, RMSE `USD 28,887,143.10`, R² `-0.3511`
     - HistGradientBoostingRegressor: MAE `USD 7,562,430.53`, RMSE `USD 21,846,753.70`, R² `0.2272`
     - Sparse currencies (`< 15` training pairs, e.g. `NGN`) safely fall back to historical mean baseline. Future outputs (`2026–2028`) are explicitly labeled `ESTIMATE ONLY` with 90% empirical holdout uncertainty intervals.
5. **Automated Incremental IATI Ingestion (`ingestion/`)**:
   - Validates incoming `activity`, `budgets`, and `transactions` batches (`ingestion/validation/schema_validator.py`), computes SHA-256 fingerprints per identifier against verified Parquet baselines (`ingestion/iati/pipeline.py`), detects `added`, `modified`, `unchanged`, and quarantined `rejected` rows, and writes immutable snapshots under `ingestion_snapshots/<run_id>/`.
6. **Security, Exports & Deployment**:
   - `bcrypt` password hashing, JWT Bearer authentication (`PyJWT`), role-based access control (`viewer`, `analyst`, `admin`), SQLAlchemy audit logging, CORS configuration, and environment-variable secret configuration (ephemeral dev secret fallback; no hardcoded secrets in code).
   - Export service (`openpyxl` multi-sheet Excel, `reportlab` PDF, UTF-8 CSV) across all 6 analytical reports.
   - Container specifications in `docker/backend.Dockerfile`, `docker/frontend.Dockerfile`, `docker/nginx.conf`, and `docker-compose.yml` (PostgreSQL 16 + FastAPI + Nginx).

## 3. Known Environment & Analytical Limitations
- **Host Tool Availability**: Neither `docker` nor `psql` is installed in the Windows host PATH, so local verification exercised SQLAlchemy on SQLite (`backend/aidintel_meta.db`), while `docker-compose.yml` targets PostgreSQL 16 (`postgresql+psycopg://`). Docker image build/boot remains unexecuted on this host and should be verified in a Docker-enabled environment.
- **Geographic Anchoring**: All 8,215 deduplicated IATI activities list India (`IN`), with 661 multi-country grants distributing partner weights across 185 country codes (`105` in USD).
- **FX Coverage**: `XDR` (IMF SDR) and `2026+` schedules have no annual WDI `PA.NUS.FCRF` rate and remain strictly unconverted in native units.
- **Multi-Year ML Uncertainty**: Recursive 2027–2028 disbursement forecasts assume the active 2025 project cohort continues without unrecorded early closures, widening uncertainty with horizon.
