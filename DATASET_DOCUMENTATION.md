# Dataset Documentation: Real-World IATI Datastore Datasets

All three datasets reside in `D:\Myprojects\BDA495` and remain completely unmodified (read-only inputs).

---

## 1. File Inventory & Structural Design

| Dataset | File Size (Bytes / Human) | Rows | Columns | Format / Encoding | Structural Grain |
|---|---|---:|---:|---|---|
| `Activity.csv` | `77,130,294` (73.56 MB) | 8,303 | 305 | UTF-8 CSV, `,` delimiter, LF | Activity snapshot level; multi-valued fields serialized as comma-separated arrays |
| `Budgets.csv` | `1,294,652,371` (1.21 GiB) | 63,169 | 267 | UTF-8 CSV, `,` delimiter, LF | One row per budget line (period), repeating 260+ activity columns |
| `Transactions.csv` | `922,823,608` (880.07 MB) | 60,772 | 298 | UTF-8 CSV, `,` delimiter, LF | One row per transaction line, repeating 270+ activity columns |

---

## 2. Key Column Mapping

### A. `Activity.csv`
- **Identifier**: `iati_identifier` (`0` nulls; `8,215` distinct IDs; `66` IDs appear 2–4 times across historical `last_updated_datetime` snapshots).
- **Title & Status**: `title_narrative`, `activity_status_code` (`1` Pipeline, `2` Implementation, `3` Finalisation, `4` Closed, `5` Cancelled, `6` Suspended).
- **Reporting Org (Donor)**: `reporting_org_ref`, `reporting_org_type`, `reporting_org_narrative`.
- **Geography**: `recipient_country_code`, `recipient_country_percentage` (all `8,303` rows contain India `IN`; `661` are multi-country), `recipient_region_code`.
- **Sectors**: `sector_vocabulary`, `sector_code`, `sector_percentage`, `sector_narrative` (comma-separated arrays mixing OECD DAC `1`, `98`, and `99`).
- **Dates**: `activity_date_type` (`1` Planned Start, `2` Actual Start, `3` Planned End, `4` Actual End) paired positionally with `activity_date_iso_date`.
- **Currency**: `default_currency` (`133` missing rows at activity level).

### B. `Budgets.csv`
- **Join Key**: `iati_identifier` (`4,754` distinct IDs; `100.00%` match `Activity.csv`).
- **Budget Classification**: `budget_type` (`1` Original = `30,197`; `2` Revised = `32,251`; Null = `721`), `budget_status` (`1` Indicative = `54,277`; `2` Committed = `5,379`; Null = `3,513`).
- **Periods & Values**: `budget_period_start_iso_date`, `budget_period_end_iso_date`, `budget_value` (`28,634` zero, `540` negative, `33,995` positive).
- **Currency**: `budget_value_currency` (`1,836` missing) + fallback `default_currency` → `0` missing effective currencies (`11` codes: `USD`, `GBP`, `EUR`, `CAD`, `DKK`, `NOK`, `INR`, `AUD`, `KRW`, `SEK`, `PKR`).

### C. `Transactions.csv`
- **Join Key**: `iati_identifier` (`8,176` distinct IDs; `100.00%` match `Activity.csv`).
- **Transaction Type**: `transaction_transaction_type_code` — **100% of rows (`60,772 / 60,772`) are Code `3` (Disbursement)**. *(Other types such as Commitments `2`, Expenditures `4`, and Interest `5` appear only in `Activity.csv`'s serialized columns.)*
- **Dates & Values**: `transaction_transaction_date_iso_date` (`2015-01-01` to `2026-12-08`), `transaction_value` (`44,433` positive, `14,243` zero, `2,096` negative reversals).
- **Currency**: `transaction_value_currency` (`27,704` missing) + fallback `default_currency` → `0` missing effective currencies (`15` codes, adding `CHF`, `XDR`, `NGN`, `VND`, `IDR`).
- **Fallback Context**: `transaction_recipient_country_code` (`99.97%` missing) and `transaction_sector_code` (`99.36%` missing) inherit Activity-level country & sector attributes.

---

## 3. Join Coverage & Known Data Anomalies
- **Coverage across `8,215` activities**:
  - `Activity ∩ Budgets ∩ Transactions`: `4,747` (`57.78%`)
  - `Transactions without Budgets`: `3,429` (`41.74%`)
  - `Budgets without Transactions`: `7` (`0.09%`)
  - `Activity only`: `32` (`0.39%`)
- **Anomalies Handled**: Embedded `\ufeff` BOM characters inside `reporting_org_ref`; `51` budget rows with `end < start`; `38` sentinel-year rows (`1900`, `9999`); `21,357` overlapping Original+Revised budget periods; `841` exact-duplicate transaction rows.

---

## 4. World Bank WDI Development Need Integration (`data/wdi/`)
Ingested via `python -m src.wdi_ingestion` from `https://api.worldbank.org/v2/` (`source=2`, `2010–2025`):
- **Country Matching:** **`179 / 185`** IATI recipient ISO-2 codes match World Bank WDI sovereign/economy series (`6` small/non-WDI territories `MS`, `NU`, `SH`, `TK`, `TW`, `WF` remain unmapped and marked `INSUFFICIENT_DATA`).
- **Integrated Indicators (`23,875` non-null observations):**
  - Poverty: `SI.POV.DDAY` (`152` countries, `977` obs)
  - Healthcare: `SH.DYN.MORT` (`177` countries, `2,655` obs), `SP.DYN.LE00.IN` (`179` countries, `2,685` obs)
  - Education: `SE.SEC.ENRR` (`170` countries, `1,856` obs), `SE.PRM.ENRR` (`175` countries, `2,156` obs)
  - Infrastructure: `EG.ELC.ACCS.ZS` (`178` countries, `2,670` obs), `SH.H2O.BASW.ZS` (`177` countries, `2,598` obs)
  - Economic & Demographic Denominators: `NY.GDP.PCAP.CD` (`177` countries, `2,788` obs), `SL.UEM.TOTL.ZS` (`165` countries, `2,626` obs), `SP.POP.TOTL` (`179` countries, `2,864` obs)
- **Missing-Data & AidData Policy:** Missing country-year observations remain null (never fabricated or interpolated). No AidData geocoded files are present in the repository (`aiddata_status = Not integrated`).
