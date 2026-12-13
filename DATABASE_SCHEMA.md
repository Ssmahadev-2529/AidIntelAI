# AIDINTEL Database & Analytical Storage Schema

## 1. Relational Application Metadata (PostgreSQL 16 / Local SQLite Fallback)
Managed via SQLAlchemy (`backend/app/core/database.py`) and tracked in `backend/migrations/001_initial_schema.sql`.

### Table: `users`
| Column | Type | Constraints | Notes |
|---|---|---|---|
| `id` | `SERIAL / INTEGER` | `PRIMARY KEY` | Auto-increment user ID |
| `username` | `VARCHAR(80)` | `UNIQUE, NOT NULL` | Login handle |
| `email` | `VARCHAR(180)` | `UNIQUE, NOT NULL` | Contact email |
| `password_hash` | `VARCHAR(255)` | `NOT NULL` | Salted `bcrypt` hash |
| `role` | `VARCHAR(24)` | `NOT NULL DEFAULT 'viewer'` | `viewer`, `analyst`, or `admin` |
| `is_active` | `BOOLEAN` | `NOT NULL DEFAULT TRUE` | Account status |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL` | UTC creation timestamp |

### Table: `audit_logs`
| Column | Type | Constraints | Notes |
|---|---|---|---|
| `id` | `SERIAL / INTEGER` | `PRIMARY KEY` | Event sequence ID |
| `username` | `VARCHAR(80)` | `NOT NULL` | Acting user |
| `action` | `VARCHAR(80)` | `NOT NULL` | e.g. `USER_REGISTER`, `USER_LOGIN`, `ROLE_UPDATE`, `INGESTION_STAGE` |
| `detail` | `TEXT` | `NOT NULL DEFAULT ''` | Event summary |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL` | UTC event timestamp |

### Table: `schema_migrations`
| Column | Type | Constraints | Notes |
|---|---|---|---|
| `version` | `VARCHAR(64)` | `PRIMARY KEY` | Applied migration tag (`001_initial_schema`) |
| `applied_at` | `TIMESTAMPTZ` | `NOT NULL` | UTC applied timestamp |

## 2. Analytical Parquet Layer (`processed/` and `output/`)
- `processed/clean/activity` (`8,215` unique activities)
- `processed/clean/budgets` (`36,363` clean effective/superseded budget rows)
- `processed/clean/transactions` (`60,572` clean transaction rows)
- `processed/clean/activity_countries` & `activity_sectors` (percentage-weighted bridge tables)
- `processed/integrated/activity_currency_summary` & `activity_currency_year_fact` (anti-fanout aggregated marts)
- `output/` Parquet + CSV analytical aggregates (`currency_utilization_summary`, `country_funding_summary`, `sector_funding_summary`, `donor_contribution_summary`, `rc_*`).
