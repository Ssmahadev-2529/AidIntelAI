# AIDINTEL – Production Audit & Live E2E Verification Report

**Audit Date:** 2026-12-13  
**Live Frontend (Vercel):** `https://aidintel-ai.vercel.app/` (`index-Dq5IaK7W.js` / commit `8bcd96f`)  
**Live Backend (Render):** `https://aidintel-backend.onrender.com/`  
**Final Live Playwright Exit Status:** **`0` (`1 passed in 39.73s`)**  

---

## 1. Root-Cause Investigation of Earlier Exit Code `1` Failures

We inspected all prior Playwright execution logs, `.playwright-mcp/console-*.log`, screenshots, and task outputs without masking failures:

| Prior Run / Log | Exit Code | Exact Exception / Failure Cause | Pages Completed Before Failure | Resolution |
|---|---|---|---|---|
| **Ad-Hoc Inline Check 1** | `1` | PowerShell parser error (`Unexpected token ')'`) from escaping `\"` inside inline `-c "..."`. Playwright did not launch. | `0/12` | Switched to clean file-based Pytest suite (`tests/test_live_production.py`). |
| **Ad-Hoc Inline Check 2** | `1` | `playwright._impl._errors.Error: Executable doesn't exist at ...\chrome-headless-shell.exe` when calling `p.chromium.launch()` without `channel="msedge"`. | `0/12` | Passed `channel="msedge"` matching [test_e2e_playwright.py](file:///D:/Myprojects/BDA495/tests/test_e2e_playwright.py). |
| **`task-1554.log`** | `1` | `TimeoutError: Timeout 30000ms exceeded — waiting for get_by_text("Activity-Level Funding Gaps").first to be visible`. | `6/12` (Overview + Pages 2–6 passed; **stopped on Page 7 `Funding Gap Investigation`** — Pages 7–12 did not complete in `task-1554`). | Replaced incorrect string `"Activity-Level Funding Gaps"` with actual page label `"Comparable Net Gap"` (and verified exact page labels `"Data Quality & Transparency"`, `"Reports & Downloads"`, `"Cleaning & Quarantine Summary"`). |
| **`.playwright-mcp/console-2026-12-13T07-28-33-548Z.log`** *(historical local dev, `12:59 PM`)* | N/A | Earlier local dev bug `TypeError: api.getMlAnomalies is not a function` at `PredictiveIntelligencePage.tsx`. | Stale pre-`702fd53` artifact. | Already resolved in [api.ts](file:///D:/Myprojects/BDA495/frontend/src/services/api.ts#L131-L134); verified absent on live Vercel/Render (`0` console errors). |
| **`task-1585.log`** *(initial `test_live_production.py`)* | `1` *(Pytest exit `1`, masked in shell wrapper by trailing `Write-Output`)* | `AssertionError: Unexpected request failures: ['GET https://tile.openstreetmap.org/2/2/1.png: net::ERR_ABORTED', ...]` (12 tiles). Test clicked `OpenStreetMap` and immediately clicked `CARTO Vector-Style`, aborting in-flight OSM tile requests. | `12/12` UI assertions finished before failing on teardown/network assertion. | Removed trailing `Write-Output` so Pytest exit status propagates natively, and ensured OSM tile loads settle via `networkidle`. |

---

## 2. Real Visual Defects Discovered & Fixed During Live Screenshot Audit

Visual inspection of `reports/live_audit/live_02_map.png` and `live_09_predictive.png` revealed **2 live production UI defects** that HTTP status checks alone missed:

1. **CARTO Watermark Tiles (`live_02_map.png` before fix):** CARTO CDN returned HTTP `200` PNG tiles stamped `"API KEY REQUIRED carto.com/basemaps/apikey"`.
   - **Fix:** Switched default basemap provider from `"carto"` to zero-key **`"osm"` (`OpenStreetMap`)** in [GlobalMapPage.tsx](file:///D:/Myprojects/BDA495/frontend/src/pages/GlobalMapPage.tsx#L26) and [WorldAidMap.tsx](file:///D:/Myprojects/BDA495/frontend/src/components/WorldAidMap.tsx#L22), verified clean in updated [live_02_map.png](file:///D:/Myprojects/BDA495/reports/live_audit/live_02_map.png).
2. **`KpiCard` Text Overflow (`live_09_predictive.png` before fix):** Long string `"HistGradientBoostingRegressor"` overflowed Card 1 horizontally across the gutter into Card 2.
   - **Fix:** Added length-aware wrapping (`text-[17px] sm:text-[19px] break-words leading-snug` when `value.length > 16`) in [KpiCard.tsx](file:///D:/Myprojects/BDA495/frontend/src/components/KpiCard.tsx#L24-L30), verified clean in updated [live_09_predictive.png](file:///D:/Myprojects/BDA495/reports/live_audit/live_09_predictive.png).

---

## 3. Final Verified Live Production Run (`task-1643.log`)

Executed after commit `8bcd96f` auto-deployed to Vercel (`index-Dq5IaK7W.js`):

```powershell
$env:PYTHONPATH = "D:\Myprojects\BDA495"
$env:AIDINTEL_LIVE_URL = "https://aidintel-ai.vercel.app"
C:\Users\ssmah\.venvs\bda495\Scripts\pytest.exe -v tests/test_live_production.py
```

- **Process Exit Code:** **`0`** (`1 passed in 39.73s`)
- **Total Duration Recorded:** `39.62s` (`reports/live_audit/live_production_results.json`)
- **Render API Requests Captured:** **`42`** (`non_2xx_3xx_responses: []`)
- **Failed Network Requests:** **`0`** (`request_failures: []`)
- **Console Errors:** **`0`** (`console_errors: []`)
- **Uncaught Page Errors:** **`0`** (`page_errors: []`)

### Page-by-Page Completion Table (Live Vercel + Render)

| # | Page / Flow Verified | Status | Duration | Verified Live Content / Interactive Check |
|---|---|---|---|---|
| 1 | **Executive Overview** | **PASS** | `7.76s` | `USD 30.42B` comparable budget, `USD Historical FX View` (`Converted USD Subtotals`), `EUR` currency switch (`EUR 10.15B`) & back to `USD` |
| 2 | **Global Funding Map** | **PASS** | `7.63s` | `105 recipient countries`, OpenStreetMap default tiles rendered with zero key watermark, clicked `IN` marker/drill-down & cleared |
| 3 | **Country Intelligence** | **PASS** | `4.43s` | `Single-Country vs. Multi-Country` weighted split & country table |
| 4 | **Sector Intelligence** | **PASS** | `1.38s` | `Top DAC Sectors` & `Comparable Sector Funding Gaps` |
| 5 | **Donor Intelligence** | **PASS** | `1.35s` | `Top Reporting Organizations` & utilization table |
| 6 | **Budget vs Disbursement** | **PASS** | `1.38s` | `Activity Budget Records` |
| 7 | **Funding Gap Investigation** | **PASS** | `0.85s` | `Comparable Net Gap` |
| 8 | **Root-Cause Explorer** | **PASS** | `0.32s` | `Multi-Country Allocation Dilution` & diagnostic cards |
| 9 | **Predictive Intelligence** | **PASS** | `7.01s` | `HistGradientBoostingRegressor` chronological forecast & `IsolationForest` anomalies cleanly contained in KPI cards |
| 10 | **Data Quality & Transparency** | **PASS** | `0.36s` | `Cleaning & Quarantine Summary` & PySpark reconciliation |
| 11 | **Activity Explorer** | **PASS** | `0.35s` | `44000-P102771` activity search & drill-down |
| 12 | **Reports & Downloads** | **PASS** | `0.39s` | `Country Funding Report` + SPA deep-route `https://aidintel-ai.vercel.app/reports` + horizontal Top Nav + dark mode + `scrollWidth <= clientWidth` |

---

## 4. Saved Test Evidence & Companion Regression Suites

- **Live JSON Summary:** [live_production_results.json](file:///D:/Myprojects/BDA495/reports/live_audit/live_production_results.json)
- **Playwright Trace Archive (local artifact, gitignored):** `reports/live_audit/live_trace.zip` (`22.0 MB`)
- **Live Screenshots:**
  - [live_01_overview.png](file:///D:/Myprojects/BDA495/reports/live_audit/live_01_overview.png)
  - [live_02_map.png](file:///D:/Myprojects/BDA495/reports/live_audit/live_02_map.png)
  - [live_09_predictive.png](file:///D:/Myprojects/BDA495/reports/live_audit/live_09_predictive.png)
  - [live_12_reports.png](file:///D:/Myprojects/BDA495/reports/live_audit/live_12_reports.png)
- **Frontend Unit Tests & Build:** `vitest run` (`6/6 passed`) and `tsc -b && vite build` (exit `0`).
- **Offline Pytest Suite:** `pytest -v tests\` (`24 passed, 1 skipped` cleanly when `AIDINTEL_LIVE_URL` is unset).
