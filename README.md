# BDA-495 / AIDINTEL – Global Development Aid Intelligence & Accountability Platform

**Theme:** Governance  
**Data Engine:** Apache PySpark 4.3.0 (Python 3.12, Java 17) | **Backend:** FastAPI + SQLAlchemy (PostgreSQL / SQLite fallback) | **Frontend:** React 18 + TypeScript + Vite + Tailwind + Plotly + React Leaflet | **Legacy UI (Preserved):** Streamlit + Plotly

## Overview
AIDINTEL upgrades the BDA-495 PySpark root-cause analysis pipeline into a full-stack financial intelligence platform while strictly preserving the three original IATI Datastore CSVs (`Activity.csv`, `Budgets.csv`, `Transactions.csv`), the `src/` PySpark pipeline, `processed/`/`output/`/`reports/` datasets, and the `dashboard/app.py` Streamlit dashboard.

### Key Engineering & Analytical Guardrails
1. **Windows-Safe Memory-Efficient PySpark Execution**: Uses `local[4]` with 6 GB driver heap, column pruning, and Arrow-backed Parquet persistence.
2. **Anti-Double-Counting Integration**:
   - Deduplicates `Activity.csv` (`8,303 -> 8,215` unique `iati_identifier`s).
   - Resolves `Original (1)` vs `Revised (2)` budget precedence (`21,449` superseded rows excluded from effective totals).
   - Aggregates Budgets and Transactions independently to `(iati_identifier, currency, year)` before joining Activity metadata.
   - Weights multi-country and multi-sector shares (`185` total partner ISO-2 country codes, `105` in USD).
3. **Strict Currency Isolation & Provenance-Tracked Multi-Currency FX**:
   - All core analytics isolate 16 native currencies cleanly.
   - Multi-currency USD conversion (`GET /api/fx/converted-summary`) uses authentic World Bank WDI / IMF IFS annual rates (`data/fx_rates_wdi.csv`, indicator `PA.NUS.FCRF`, 531 rows across 15 currencies). Currencies/years lacking official rates (e.g., `XDR`, post-2025 years) are never fabricated and remain explicitly reported as unconverted native remainders.
4. **Epistemic Integrity**:
   - Root-Cause Explorer separates observed facts from structural hypotheses and limitations.
   - ML forecasting uses chronological train/test splits (`2016–2022` train, `2023–2025` holdout) against Naive Persistence and Ridge baselines, explicitly marking projections (`2026–2028`) as **ESTIMATE ONLY** with 90% uncertainty intervals.
   - Statistical anomaly flags (`IsolationForest`) explicitly note that outliers never imply fraud or misuse.

## Project Structure
```text
D:\Myprojects\BDA495\
├── Activity.csv / Budgets.csv / Transactions.csv  # Read-only raw IATI CSVs
├── src\                                           # PySpark Bronze/Silver/Gold pipeline (preserved + medallion_network_analysis.py)
├── processed\, output\, reports\, logs\           # Verified Parquet, CSV & JSON outputs
├── output\gold\                                   # Medallion lineage JSON + Gold donor_recipient_network Parquet/CSV
├── dashboard\app.py                               # Original 9-tab Streamlit app (preserved)
├── data\fx_rates_wdi.csv                          # World Bank WDI PA.NUS.FCRF historical FX table
├── data\wdi\                                      # World Bank WDI 15 poverty, health & socio-economic indicators
├── output\development_need\                       # PySpark 5-tier DNI, Aid Alignment, Sector Mismatch & Panel Parquet
├── output\geospatial_subnational\                 # PySpark subnational coordinates (2,386 acts) & separated flows
├── output\spark_benchmark\                        # Real Spark 4.3.0 UI Performance Lab measurements (18 runs)
├── sql\ & notebooks\                              # Spark SQL query collection & 3 PySpark Jupyter notebooks
├── backend\app\                                   # FastAPI REST API, SQLAlchemy RBAC, FX, RAG, Proposals, Impact & Dev Need
├── frontend\src\                                  # React + TS + Vite 24-page dashboard, Leaflet maps & Global Search
├── ml\                                            # Anomaly detection, forecasting & evaluation
├── ingestion\                                     # Non-destructive incremental CSV staging & CDC diff
├── tests\                                         # Pytest API, FX, ML, ingestion, RBAC & Playwright E2E
├── docker\ & docker-compose.yml                   # Postgres 16 + FastAPI + Nginx production stack
├── .env.example
├── AIDINTEL_TECHNICAL_REPORT.md
└── TEST_REPORT.md
```

## Setup & Execution

### 1. Run Existing PySpark Pipeline + WDI Development Need Engine (Optional — Precomputed Outputs Already Present)
```powershell
cd D:\Myprojects\BDA495
$env:PYTHONPATH = "D:\Myprojects\BDA495"
C:\Users\ssmah\.venvs\bda495\Scripts\python.exe -m src.wdi_ingestion
C:\Users\ssmah\.venvs\bda495\Scripts\python.exe -m src.main
```

### 2. Launch AIDINTEL FastAPI Backend + React Frontend (Local Development)
Terminal 1 (FastAPI API + Swagger UI at `http://127.0.0.1:8000/docs`):
```powershell
cd D:\Myprojects\BDA495
$env:PYTHONPATH = "D:\Myprojects\BDA495"
C:\Users\ssmah\.venvs\bda495\Scripts\uvicorn.exe backend.app.main:app --host 127.0.0.1 --port 8000
```
Terminal 2 (React + Vite UI at `http://127.0.0.1:5173`):
```powershell
cd D:\Myprojects\BDA495\frontend
npm run dev -- --host 127.0.0.1 --port 5173
```

### 3. Legacy Streamlit Dashboard (Preserved)
```powershell
cd D:\Myprojects\BDA495
C:\Users\ssmah\.venvs\bda495\Scripts\streamlit.exe run dashboard\app.py
```

### 4. Production Docker Stack (Hosts with Docker & Compose)
```powershell
Copy-Item .env.example .env  # Fill AIDINTEL_PG_PASSWORD & AIDINTEL_JWT_SECRET_KEY
docker compose up --build
```
Access UI at `http://localhost:3000` and API docs at `http://localhost:8000/docs`.

### 5. Run Full Automated Verification Suite
```powershell
cd D:\Myprojects\BDA495
$env:PYTHONPATH = "D:\Myprojects\BDA495"
C:\Users\ssmah\.venvs\bda495\Scripts\pytest.exe -v tests\
```
