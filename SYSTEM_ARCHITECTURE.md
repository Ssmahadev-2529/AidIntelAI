# AIDINTEL System Architecture

## 1. End-to-End Platform Architecture

```text
IATI Raw CSVs (Activity.csv, Budgets.csv, Transactions.csv)  [Read-Only]
       │
       ├──► ingestion/ (Schema Validator + SHA-256 CDC + Snapshots)
       │
       ▼
PySpark Engine (src/*.py: Validation, Cleaning, Integration, Analytics, RCA, Development Need)
       │
       ├──► World Bank WDI API v2 (data/wdi/: 10 Indicators across 179/185 IATI countries)
       ▼
Apache Parquet & JSON Outputs (processed/, output/, output/development_need/, reports/)
       │
       ├──────────────┬──────────────────────────┐
       ▼              ▼                          ▼
Streamlit App   FastAPI Backend            ML & Statistical Engine
(dashboard/)    (backend/app/main.py)      (ml/ + scipy.stats)
                      │
                      ├──► Gold Medallion Layer (output/gold/donor_recipient_network + lineage JSON)
                      ├──► SQLAlchemy ORM (PostgreSQL 16 / SQLite + weight presets)
                      ├──► FX & WDI Need Service (PA.NUS.FCRF + Configurable Need Index)
                      ├──► Grounded RAG (TF-IDF + DataStore), Proposal & Impact Services
                      └──► Export Service (CSV / XLSX / PDF)
                      │
                      ▼ REST / JSON (/api/*)
               React + TypeScript + Vite Frontend
               (21 Pages across Aid Flow, Development Need, & Practitioner AI Workflows)
```

## 2. Backend Serving Architecture
- **Startup Cache (`DataStore`)**: `backend/app/services/data_store.py` loads all verified Parquet tables and JSON reports into memory once at FastAPI startup so HTTP requests resolve in milliseconds without launching Spark JVMs per request.
- **Router Layer (`backend/app/api/`)**: Separated into Health (`routes_health.py`), Core Analytics (`routes_analytics.py`), Development Need (`routes_development.py`), Activity Drilldown (`routes_activities.py`), FX (`routes_fx.py`), Machine Learning (`routes_ml.py`), Practitioner AI/Proposals/Impact/Geospatial (`routes_intelligence.py`), Ingestion (`routes_ingestion.py`), Auth/RBAC (`routes_auth.py`), and Exports (`routes_reports.py`).
- **Security Layer**: `bcrypt` password hashing, HS256 JWT bearer tokens (`PyJWT`), RBAC role guards (`viewer`, `analyst`, `admin`), Pydantic validation, CORS middleware, and `audit_logs` tracking.

## 3. Frontend Architecture
- **State & Filtering**: `FilterProvider` (`frontend/src/hooks/useFilters.tsx`) synchronizes currency, year bounds (`1990–2054`), country, sector, donor, search text, and dark/light theme across all 21 views, alongside header **Unified Global Search** jump navigation (`AppLayout.tsx`).
- **Visualizations**: Responsive `PlotlyChart.tsx` wrapper (`plotly.js-dist-min`), zero-key `WorldAidMap.tsx` (`react-leaflet` over 185 country centroids with sector/donor filtering, 2-country comparison, and Gold stakeholder flows), and paginated `DataTable.tsx`.
