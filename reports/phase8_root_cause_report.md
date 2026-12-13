# Phase 8: Evidence-Based Root-Cause Analysis Report

Generated: 2026-12-11T22:32:39

> **Analytical Principle**: This report separates **observed dataset facts** from **candidate structural/reporting explanations**. Funding gaps do not imply corruption or misuse.

## 1. Observed Drivers of Apparent Funding Differences

### Driver A — Reporting-Period Horizon Mismatch (`rc_period_mismatch`)
- In **USD**, out of **47,923,224,397.97** total effective budget across all years, **5,975,178,679.35** precedes 2015 and **11,532,459,606.84** falls after 2026 (**36.53%** outside `Transactions.csv`'s 2015–2026 window).
- *Possible Explanation*: Multi-year infrastructure/credit projects retain legacy pre-2015 budgets and forward 2027+ projections in IATI while `Transactions.csv` covers 2015–2026 disbursements only.

### Driver B — Unbudgeted Donor Reporting (`rc_unbudgeted_donors`)
- **Asian Development Bank** (`USD`, `UNBUDGETED_DISBURSEMENT`): **336** activities with **30,812,305,711.44** net disbursements without matching period budgets.
- **Asian Development Bank** (`INR`, `UNBUDGETED_DISBURSEMENT`): **28** activities with **10,100,000,000.00** net disbursements without matching period budgets.
- **World Bank** (`USD`, `ZERO_ALIGNED_BUDGET_WITH_TX`): **64** activities with **3,047,830,326.00** net disbursements without matching period budgets.
- **Ministry of Foreign Affairs, Denmark** (`DKK`, `UNBUDGETED_DISBURSEMENT`): **85** activities with **2,023,508,377.27** net disbursements without matching period budgets.
- **World Bank** (`USD`, `ZERO_VALUE_BUDGET_ONLY`): **16** activities with **1,823,193,057.00** net disbursements without matching period budgets.
- **British International Investment plc** (`USD`, `UNBUDGETED_DISBURSEMENT`): **57** activities with **1,300,777,316.32** net disbursements without matching period budgets.
- *Possible Explanation*: Several multilateral banks, crowdfunding platforms (e.g., GlobalGiving), and bilateral agencies publish transaction feeds without populating IATI `<budget>` blocks.

### Driver C — Budget Revisions (`rc_budget_revisions`)
- Across **238** USD activities with both Original (`1`) and Revised (`2`) budgets for identical 2015–2026 periods (14,415 periods): Original = **50,413,920,432.49**, Revised = **22,406,775,642.23** (net delta = **-28,007,144,790.26**, **-55.55%**; 78 upward vs 8,206 downward).
- *Possible Explanation*: Mid-project scope adjustments, extensions, or cancellations shift revised budgets substantially from initial baseline plans.

### Driver D — Project Schedule Delays (`rc_schedule_delays`)
- USD `ON_TIME_OR_EARLY (<=0d)`: **1,142** activities | Aligned Budget = **27,861,978,268.60** | Disbursement = **33,252,059,511.36** | Utilization = **119.35%**
- USD `MAJOR_DELAY (>180d)`: **346** activities | Aligned Budget = **1,712,098,518.20** | Disbursement = **2,247,348,692.08** | Utilization = **131.26%**
- USD `MODERATE_DELAY (1-180d)`: **224** activities | Aligned Budget = **656,372,466.13** | Disbursement = **860,256,782.81** | Utilization = **131.06%**
- USD `MISSING_PLANNED_OR_ACTUAL_DATES`: **51** activities | Aligned Budget = **185,136,858.85** | Disbursement = **110,030,986.92** | Utilization = **59.43%**
- *Possible Explanation & Limitation*: Projects with recorded end-date extensions (`>0d`) often remain active longer and disburse over extended horizons (or underwent downward Revised budget adjustments), whereas activities missing planned/actual dates show lower observed utilization (`59.43%`). Because `COALESCE(end_delay_days, start_delay_days)` mixes start and end variances and lacks disbursement-level target schedules, delay alone is only a partial driver.

### Driver E — Project Lifecycle Status (`rc_activity_status`)
- USD `Finalisation` (code `3`): **388** activities | Budget = **22,334,132,109.57** | Disbursement = **29,645,034,908.68** | Utilization = **132.73%**
- USD `Implementation` (code `2`): **672** activities | Budget = **4,791,772,411.61** | Disbursement = **5,267,684,587.14** | Utilization = **109.93%**
- USD `Closed` (code `4`): **609** activities | Budget = **2,175,946,642.60** | Disbursement = **1,548,664,682.22** | Utilization = **71.17%**
- USD `Pipeline / Identification` (code `1`): **94** activities | Budget = **1,113,734,948.00** | Disbursement = **8,311,795.13** | Utilization = **0.75%**
- *Possible Explanation*: Pipeline (`1`) and active Implementation (`2`) projects naturally exhibit lower utilization than Finalisation (`3`) or Closed (`4`) projects because disbursements are still ongoing.