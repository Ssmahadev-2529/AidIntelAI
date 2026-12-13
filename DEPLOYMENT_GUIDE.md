# AIDINTEL Deployment & Setup Guide

## 1. Local Windows Development Setup

### Prerequisites
- Python `3.12` virtualenv at `C:\Users\ssmah\.venvs\bda495` (dependencies in `requirements.txt`)
- Node.js `v24+` & `npm` (`frontend/package.json`)
- Java 17 (`JAVA_HOME`) only if re-running the optional `src.main` PySpark batch pipeline.

### Install Dependencies
```powershell
cd D:\Myprojects\BDA495
uv pip install --python C:\Users\ssmah\.venvs\bda495\Scripts\python.exe -r requirements.txt
cd D:\Myprojects\BDA495\frontend
npm install
```

### Start Services
**Terminal 1 — FastAPI Backend (`http://127.0.0.1:8000/docs`)**
```powershell
cd D:\Myprojects\BDA495
$env:PYTHONPATH = "D:\Myprojects\BDA495"
C:\Users\ssmah\.venvs\bda495\Scripts\uvicorn.exe backend.app.main:app --host 127.0.0.1 --port 8000
```

**Terminal 2 — React Frontend (`http://127.0.0.1:5173`)**
```powershell
cd D:\Myprojects\BDA495\frontend
npm run dev -- --host 127.0.0.1 --port 5173
```

## 2. Production Docker & PostgreSQL 16 Deployment
*(Verified on Docker-capable Linux/Windows hosts with Docker Compose v2+)*

1. Configure environment secrets without committing `.env`:
   ```powershell
   Copy-Item .env.example .env
   # Set strong AIDINTEL_PG_PASSWORD, AIDINTEL_JWT_SECRET_KEY, and optional AIDINTEL_BOOTSTRAP_ADMIN_SECRET
   ```
2. Build and launch Postgres 16 + FastAPI Backend + Nginx React Frontend:
   ```powershell
   docker compose up --build -d
   ```
3. Verify health and endpoints:
   - UI: `http://localhost:3000/`
   - API Health: `http://localhost:8000/api/health`
   - Swagger Docs: `http://localhost:8000/docs`
4. `processed/`, `output/`, and `reports/` mount read-only (`:ro`), while `ingestion_snapshots/` persists uploaded incremental batches.

## 3. Geospatial Map Configuration (Zero-Key Default)
- **Global Funding Map** runs completely via **React Leaflet** (`react-leaflet`) with switchable **CARTO** and **OpenStreetMap** basemap tiles covering all `185` IATI country centroids.
- **Zero credentials, API keys, or billing accounts are required.**


