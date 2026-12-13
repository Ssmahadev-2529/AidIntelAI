# AIDINTEL API Documentation

Interactive Swagger/OpenAPI UI is served automatically at `http://127.0.0.1:8000/docs` (schema at `/openapi.json`). All endpoints are prefixed with `/api`.

## Health & Metadata
- `GET /api/health` — Backend liveness and loaded dataset counts.
- `GET /api/currencies` — Utilization, comparable budgets, disbursements, gaps, and unbudgeted totals across all 16 native currencies.

## Core Financial Analytics
- `GET /api/overview?currency=USD&year_start=2015&year_end=2026&country=&sector=&donor=&search=` — Filtered KPI totals, lifecycle breakdown, and currency matrix.
- `GET /api/countries?...&page=1&page_size=200` — Country-wise percentage-weighted budgets, disbursements, and single vs. multi-country split breakdown.
- `GET /api/sectors?...&page=1&page_size=50` — Primary OECD DAC sector allocations and India-weighted shares.
- `GET /api/donors?...&page=1&page_size=50` — Reporting organization budgets, disbursements, reversals, and comparable utilization.
- `GET /api/budgets?...&page=1&page_size=50` — Activity-level Original, Revised, Effective, Pre-2015, and Post-2026 budgets.
- `GET /api/disbursements?...&page=1&page_size=50` — Gross disbursements, negative reversals, and net disbursements.
- `GET /api/funding-gaps?...&sort_by=abs_gap|positive_gap|negative_gap|utilization_desc&page=1&page_size=50` — Comparable `ALIGNED_COMPARABLE` gap investigation + unusual pattern alerts.
- `GET /api/yearly-trends?...` — Annual budget revisions, net disbursements, and YoY growth.
- `GET /api/root-causes?currency=USD` — 7 evidence-backed root-cause cards + diagnostic sub-tables.
- `GET /api/data-quality` — Validation, cleaning quarantine, reconciliation, and join feasibility summaries (`reports/*.json`).
- `GET /api/activities` & `GET /api/activities/{activity_id:path}` — Activity registry pagination and full detail inspection (supports `/` inside IATI IDs).

## Multi-Currency FX & Machine Learning
- `GET /api/fx/rates?currency=` — Verified World Bank WDI `PA.NUS.FCRF` annual historical FX rates.
- `GET /api/fx/converted-summary?year_start=2015&year_end=2026` — Converted USD subtotals alongside explicit unconverted native remainders.
- `GET /api/ml/anomalies?currency=USD&top_n=25` — `IsolationForest` outlier detection + unusual donor rollup.
- `GET /api/ml/forecast?currency=USD&horizon_years=3` — Chronological holdout evaluation vs. baselines + 2026–2028 estimates with 90% CI.

## Security, Exports & Incremental Ingestion
- `POST /api/auth/register` — Register `viewer` (or privileged roles with `X-Bootstrap-Secret`).
- `POST /api/auth/login` — Obtain Bearer JWT (`200`) or reject invalid credentials (`401`).
- `GET /api/auth/me` — Authenticated user profile (`401` if missing token).
- `PATCH /api/auth/users/{username}/role` — Admin-only role promotion (`403` for non-admin).
- `GET /api/auth/audit-logs` — Admin/Analyst security audit log history.
- `GET /api/reports/catalog` & `GET /api/reports/export/{report_type}?format=csv|xlsx|pdf&currency=USD` — Downloadable reports for `countries`, `donors`, `sectors`, `utilization`, `root-causes`, `data-quality`.
- `GET /api/ingestion/history` & `POST /api/ingestion/stage-csv` — Incremental IATI CSV validation and SHA-256 diff staging (requires `analyst` or `admin` JWT).
