# AIDINTEL System Architecture

## 1. End-to-End Platform Architecture

```text
IATI Raw CSVs (Activity.csv, Budgets.csv, Transactions.csv)  [Read-Only]
       │
       ├──► ingestion/ (Schema Validator + SHA-256 CDC + Snapshots)
       │
       ▼
PySpark Engine (src/*.py: Validation, Cleaning, Integration, Analytics, RCA)
       │
       ▼
Apache Parquet & JSON Outputs (processed/, output/, reports/)
       │
       ├──────────────┬──────────────────────────┐
       ▼              ▼                          ▼
Streamlit App   FastAPI Backend            ML Engine (ml/)
(dashboard/)    (backend/app/main.py)      (IsolationForest + HGBR)
                      │
                      ├──► SQLAlchemy ORM (PostgreSQL 16 / SQLite fallback)
                      ├──► FX Service (World Bank WDI PA.NUS.FCRF CSV)
                      └──► Export Service (CSV / XLSX / PDF)
                      │
                      ▼ REST / JSON (/api/*)
               React + TypeScript + Vite Frontend
               (12 Pages, Plotly, React Leaflet Map, RBAC Sign-In)
```

## 2. Backend Serving Architecture
- **Startup Cache (`DataStore`)**: `backend/app/services/data_store.py` loads all verified Parquet tables and JSON reports into memory once at FastAPI startup so HTTP requests resolve in milliseconds without launching Spark JVMs per request.
- **Router Layer (`backend/app/api/`)**: Separated into Health (`routes_health.py`), Core Analytics (`routes_analytics.py`), Activity Drilldown (`routes_activities.py`), FX (`routes_fx.py`), Machine Learning (`routes_ml.py`), Ingestion (`routes_ingestion.py`), Auth/RBAC (`routes_auth.py`), and Exports (`routes_reports.py`).
- **Security Layer**: `bcrypt` password hashing, HS256 JWT bearer tokens (`PyJWT`), RBAC role guards (`viewer`, `analyst`, `admin`), Pydantic validation, CORS middleware, and `audit_logs` tracking.

## 3. Frontend Architecture
- **State & Filtering**: `FilterProvider` (`frontend/src/hooks/useFilters.tsx`) synchronizes currency, year bounds (`1990–2054`), country, sector, donor, search text, and dark/light theme across all 12 views.
- **Visualizations**: Responsive `PlotlyChart.tsx` wrapper (`plotly.js-dist-min`), `WorldAidMap.tsx` (`react-leaflet` over 185 country centroids), and paginated `DataTable.tsx`.
