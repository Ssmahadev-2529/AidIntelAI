# AIDINTEL Testing Report

## 1. Execution Summary
All automated verification suites ran directly against the live AIDINTEL codebase and verified Parquet/JSON outputs generated from the real IATI CSVs.

### Commands Executed
1. **Frontend Unit & Component Tests (`Vitest` + `@testing-library/react`)**:
   ```powershell
   cd D:\Myprojects\BDA495\frontend; npm test
   ```
   - Result: **5 passed, 0 failed** (`src/__tests__/components.test.tsx`).
2. **Frontend TypeScript + Production Bundle (`tsc -b && vite build`)**:
   ```powershell
   cd D:\Myprojects\BDA495\frontend; npm run build
   ```
   - Result: Exit code `0` (`dist/` built cleanly).
3. **Python Pytest Suite (API, FX, ML, Ingestion, RBAC/Exports, Playwright E2E)**:
   ```powershell
   cd D:\Myprojects\BDA495; $env:PYTHONPATH="D:\Myprojects\BDA495"
   C:\Users\ssmah\.venvs\bda495\Scripts\pytest.exe -v tests\
   ```
   - Result: **24 passed, 0 failed** (`19.80s`):
     - `tests/test_api.py` (14): Health/OpenAPI, 16-currency summary reconciliation, USD/EUR/GBP/CAD/INR overview parity against CSVs, pre-2015 comparability guard, country/sector weight conservation, donors/budgets/disbursements/gaps, yearly trends, root causes, data quality, `/` activity ID drilldown, 404/422 error checks.
     - `tests/test_fx.py` (3): Multi-country root-cause card, WDI `PA.NUS.FCRF` provenance check, unconverted `XDR` remainder verification.
     - `tests/test_ml.py` (3): `IsolationForest` USD anomalies, chronological `2016–2022` train / `2023–2025` test benchmark vs Naive & Ridge baselines + 90% CI bounds, `NGN` sparse-currency fallback.
     - `tests/test_ingestion.py` (1): Authenticated incremental CSV validation, SHA-256 added/modified/unchanged/quarantined classification, immutable snapshot storage.
     - `tests/test_security_and_exports.py` (2): `bcrypt` register/login, JWT `/api/auth/me`, self-escalation `403`, viewer `403` on ingestion, admin role update & audit log, CSV/Excel/PDF exports for all 6 report types.
     - `tests/test_e2e_playwright.py` (1): Live FastAPI + Vite preview headless Chromium run across all 12 React pages, FX View toggle, EUR/USD filters, viewer registration modal, dark mode toggle, zero JS/console errors.
4. **Legacy Core Preservation Verification**:
   - `python -m py_compile dashboard\app.py src\*.py`: Exit code `0`.
   - Streamlit `AppTest.from_file('dashboard/app.py').run()`: **Passed** (`9` tabs verified, zero exceptions).

## 2. Environment Checks Not Executed on Local Machine
- `docker compose up --build` and PostgreSQL 16 live container startup were not executed locally because `docker` and `psql` are not installed on this Windows host. Database ORM and migrations were verified against SQLite (`backend/aidintel_meta.db`).
