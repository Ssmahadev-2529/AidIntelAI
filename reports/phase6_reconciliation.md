# Phase 6: Data Integration & Source Reconciliation Report

Generated: 2026-12-11T22:23:11

- **Reconciliation Status**: **PASSED** (max budget diff = `1.525879e-05`, max tx diff = `4.577637e-05`)

## Integrated Table Row Counts
- `budget_activity_currency_year`: **12,206**
- `tx_activity_currency_year`: **15,452**
- `activity_currency_year_fact`: **20,293**
- `activity_currency_summary`: **8,205**

## Comparability Status Breakdown (Activity-Currency Grain)
| Status | Activity-Currency Pairs |
|---|---:|
| `ALIGNED_COMPARABLE` | 3,455 |
| `UNBUDGETED_DISBURSEMENT` | 3,437 |
| `ZERO_ALIGNED_BUDGET_WITH_TX` | 1,195 |
| `ZERO_VALUE_BUDGET_ONLY` | 97 |
| `CURRENCY_MISMATCH_UNBUDGETED_CCY` | 17 |
| `BUDGET_OUTSIDE_TX_WINDOW` | 4 |

## Currency-Level Source vs. Integrated Reconciliation
| Currency | Clean Source Budget | Integrated Budget | Diff | Clean Source Net Tx | Integrated Net Tx | Diff |
|---|---:|---:|---:|---:|---:|---:|
| AUD | 19,435,416.00 | 19,435,416.00 | 0.0000 | 70,625,295.00 | 70,625,295.00 | 0.0000 |
| CAD | 2,340,014,746.01 | 2,340,014,746.01 | 0.0000 | 2,134,501,648.10 | 2,134,501,648.10 | 0.0000 |
| CHF | 0.00 | 0.00 | 0.0000 | 49,797,928.00 | 49,797,928.00 | 0.0000 |
| DKK | 99,992,323.00 | 99,992,323.00 | 0.0000 | 2,060,425,720.95 | 2,060,425,720.95 | 0.0000 |
| EUR | 11,964,140,415.40 | 11,964,140,415.40 | 0.0000 | 7,561,626,234.81 | 7,561,626,234.81 | 0.0000 |
| GBP | 2,425,042,746.16 | 2,425,042,746.16 | 0.0000 | 1,218,973,639.17 | 1,218,973,639.17 | 0.0000 |
| IDR | 0.00 | 0.00 | 0.0000 | 220,401,600.00 | 220,401,600.00 | 0.0000 |
| INR | 1,208,630,504.00 | 1,208,630,504.00 | 0.0000 | 12,032,310,144.00 | 12,032,310,144.00 | 0.0000 |
| KRW | 1,636,981,352.00 | 1,636,981,352.00 | 0.0000 | 904,083,474.00 | 904,083,474.00 | 0.0000 |
| NGN | 0.00 | 0.00 | 0.0000 | 49,895,717.88 | 49,895,717.88 | 0.0000 |
| NOK | 552,484,350.00 | 552,484,350.00 | 0.0000 | 498,047,444.00 | 498,047,444.00 | 0.0000 |
| PKR | 797,452.00 | 797,452.00 | 0.0000 | 0.00 | 0.00 | 0.0000 |
| SEK | 34,355,440.00 | 34,355,440.00 | 0.0000 | 2,532,000.00 | 2,532,000.00 | 0.0000 |
| USD | 47,923,224,397.97 | 47,923,224,397.97 | 0.0000 | 75,493,152,647.56 | 75,493,152,647.56 | 0.0000 |
| VND | 0.00 | 0.00 | 0.0000 | 107,802,576.00 | 107,802,576.00 | 0.0000 |
| XDR | 0.00 | 0.00 | 0.0000 | 201,790,903.66 | 201,790,903.66 | 0.0000 |