# Phase 4: Financial Data Validation Report

Generated: 2026-12-11T22:20:04

## 1. Budgets Financial & Period Validation
- Total raw rows: **63,169**
- Positive / Zero / Negative: **33,995** / **28,634** / **540**
- Non-numeric values: **0**
- Missing effective currency (after `default_currency` fallback): **0**
- Invalid dates / `end < start`: **0** / **51**
- Out-of-range sentinel years (`<1990` or `>2055`): **39**
- Period horizon split: Pre-2015 = **14,995**, Aligned 2015–2026 = **41,825**, Post-2026 = **6,349**
- **Original (`1`) vs Revised (`2`) Period Overlap**: **21,357** identical `(activity, start, end, currency)` periods across **246** activities contain BOTH Original and Revised budget entries (requiring Revised-over-Original precedence to prevent double counting).

## 2. Transactions Financial & Type Validation
- Total raw rows: **60,772**
- Positive / Zero / Negative reversals: **44,433** / **14,243** / **2,096**
- Missing effective currency (after `default_currency` fallback): **0**
- Invalid dates: **0**
- **Transaction Types in `Transactions.csv`**: 100% of rows (`60,772`) are Code `3` (**Disbursement**).

### Context: Embedded Transaction Types in `Activity.csv`
| Code | IATI Meaning | Embedded Occurrences in Activity.csv |
|---|---|---:|
| `3` | Disbursement | 65,630 |
| `5` | Interest Payment | 35,220 |
| `4` | Expenditure | 33,063 |
| `6` | Loan Repayment | 32,739 |
| `2` | Outgoing Commitment | 14,414 |
| `1` | Incoming Funds | 9,414 |
| `11` | Incoming Commitment | 8,338 |
| `7` | Reimbursement | 103 |
| `8` | Purchase of Equity | 83 |
| `10` | Credit Guarantee | 3 |

## 3. Cross-Dataset Currency Compatibility
- Activities in both Budgets & Transactions: **4,741**
- Activities with matching native currency: **4,738**
- Activities with currency mismatch only (Budget currency != Tx currency): **3**