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

### Start Services (Single-Port Local Production Mode)
Build the React production bundle (`frontend/dist`) and launch FastAPI on port `8000` (serves UI, API, and Swagger docs from one process):
```powershell
cd D:\Myprojects\BDA495\frontend; npm run build
cd D:\Myprojects\BDA495
$env:PYTHONPATH = "D:\Myprojects\BDA495"
C:\Users\ssmah\.venvs\bda495\Scripts\uvicorn.exe backend.app.main:app --host 0.0.0.0 --port 8000
```
- **Production App:** `http://localhost:8000/`
- **API Docs (Swagger):** `http://localhost:8000/docs`

### Start Services (Development Mode with Hot Reload)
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

## 3. Cloud Deployment (Backend First -> Vercel Frontend)

### Step A: Deploy FastAPI Backend First (Render / Railway / Docker)
The repository includes `render.yaml`, slim `requirements-backend.txt`, and `docker/backend.Dockerfile` (packages `backend/`, `ml/`, `ingestion/`, `data/`, `processed/`, `output/`, `reports/` without the 2.3 GB raw CSVs and binds `${PORT:-8000}`).

1. **Render Blueprint (1-Click)**:
   - Open Render Dashboard -> **New +** -> **Blueprint** -> select GitHub repo `Ssmahadev-2529/AidIntelAI`.
   - Render detects `render.yaml` (`aidintel-backend`), builds `docker/backend.Dockerfile`, sets `AIDINTEL_BASE_DIR=/app`, generates `AIDINTEL_JWT_SECRET_KEY`, and allows Vercel preview/production domains via `AIDINTEL_CORS_ORIGIN_REGEX=https://.*\.vercel\.app`.
   - Wait for `/api/health` to return `200 OK` and copy your backend URL (e.g. `https://aidintel-backend.onrender.com`).
2. **Railway / Generic Docker Alternative**:
   - Build from `docker/backend.Dockerfile` (context `.`) and set `AIDINTEL_BASE_DIR=/app`, `AIDINTEL_JWT_SECRET_KEY=<strong-random-secret>`, and `AIDINTEL_CORS_ORIGIN_REGEX=https://.*\.vercel\.app`.

### Step B: Deploy React Frontend on Vercel
1. Ensure `VITE_API_BASE_URL` points to your deployed backend `/api` URL (e.g. `https://aidintel-backend.onrender.com/api`).
2. Deploy `frontend/` (`frontend/vercel.json` handles SPA routing):
   ```powershell
   cd D:\Myprojects\BDA495\frontend
   vercel login
   vercel env add VITE_API_BASE_URL production
   vercel --prod
   ```
   *(Or import `Ssmahadev-2529/AidIntelAI` in Vercel Dashboard with **Root Directory** = `frontend`, **Framework Preset** = `Vite`, and Environment Variable `VITE_API_BASE_URL` = `https://<your-backend-host>/api`.)*

## 4. Geospatial Map Configuration (Zero-Key Default)
- **Global Funding Map** runs completely via **React Leaflet** (`react-leaflet`) with switchable **CARTO** and **OpenStreetMap** basemap tiles covering all `185` IATI country centroids.
- **Zero credentials, API keys, or billing accounts are required.**


