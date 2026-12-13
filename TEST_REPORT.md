# AIDINTEL Automated Verification & Test Report

**Execution Command:**
```powershell
cd D:\Myprojects\BDA495
$env:PYTHONPATH = "D:\Myprojects\BDA495"
C:\Users\ssmah\.venvs\bda495\Scripts\pytest.exe -v tests\test_api.py tests\test_fx.py tests\test_ml.py tests\test_ingestion.py tests\test_security_and_exports.py tests\test_e2e_playwright.py
```

**Frontend Build Check:**
```powershell
cd D:\Myprojects\BDA495\frontend
npm run build
```
Result: `tsc -b && vite build` exited `0` (1,647 modules transformed into `dist/`).

## Automated Pytest Suite Summary (`24 passed, 0 failed`)

| Suite | Tests | Scope Verified | Status |
|---|---|---|---|
| `tests/test_api.py` | 14 | OpenAPI/Health, 16-currency summary parity, USD/EUR/GBP/CAD/INR reconciliation vs CSVs, pre-2015 comparability guard, country/sector weight conservation, donors/budgets/disbursements/gaps, yearly trends, root causes, data quality, `/` activity ID drilldown, 404/422 validation | PASSED |
| `tests/test_fx.py` | 3 | 7th Multi-Country root-cause finding, WDI `PA.NUS.FCRF` FX provenance metadata, missing FX rates (`XDR`) never fabricated and isolated into unconverted remainders | PASSED |
| `tests/test_ml.py` | 3 | `IsolationForest` anomaly scoring (`5,246` USD records), chronological `2016–2022` / `2023–2025` benchmark vs Naive Persistence & Ridge + 90% CI bounds, sparse-currency (`NGN`) fallback | PASSED |
| `tests/test_ingestion.py` | 1 | Analyst-authenticated incremental CSV staging, SHA-256 `unchanged`/`modified`/`added` diffing, invalid row quarantine, immutable snapshot report, raw CSV preservation | PASSED |
| `tests/test_security_and_exports.py` | 2 | JWT + `bcrypt` register/login lifecycle, self-escalation `403` guard, viewer vs analyst/admin RBAC (`403`/`200`), admin role promotion & audit log, CSV/Excel (`openpyxl`)/PDF (`reportlab`) exports across all 6 reports | PASSED |
| `tests/test_e2e_playwright.py` | 1 | Live FastAPI + Vite production preview in headless Chromium (`msedge`), navigating all 12 React pages, Historical FX toggle, EUR/USD currency filter switch, viewer account registration, dark mode toggle, zero uncaught page/console errors | PASSED |

## Non-Executed Checks
- `docker compose up --build` and PostgreSQL 16 live container healthcheck could not run on this machine because `docker` and `psql` are absent from the local PATH.
