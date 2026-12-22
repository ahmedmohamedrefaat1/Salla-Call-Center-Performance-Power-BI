# Data Dictionary

This document describes both the **raw source CSV files** (`data/raw/`) preserved for Power BI compatibility and the **standardized clean dataset** (`data/processed/salla_call_center_clean.csv`) produced by `analysis/verify_kpis.py`.

---

## 1. Raw Source Files (`data/raw/`)

| File Name | Rows | Date Range | Notes |
|:--|--:|:--|:--|
| `Sallah Call Center Data Base - Feb.csv` | 84 | 2022-02-01 to 2022-02-28 | `Month` formatted as `22-Feb` |
| `Sallah Call Center Data Base - Mar .csv` | 93 | 2022-03-01 to 2022-03-31 | Trailing space before `.csv`; `Month` formatted as `Mar-22` |
| `Sallah Call Center Data Base -Apr.csv` | 90 | 2022-04-01 to 2022-04-30 | Missing space after hyphen; `Month` formatted as `Apr-22` |
| **Total** | **267** | **89 unique days** | **3 projects × 89 days = 267 rows** |

> **Preservation Policy:** Raw filenames and headers are intentionally preserved untouched in `data/raw/` so Power BI Desktop (`dashboard/Salla.pbix`) Power Query connections remain reproducible without breaking source references.

---

## 2. Raw Schema (11 Columns)

| # | Column Name | Data Type | Granularity / Description | Known Data Quality Quirks |
|--:|:--|:--|:--|:--|
| 1 | `Project` | String | Call center queue/project (`Project A`, `Project B`, `Project C`) | Clean; 89 rows per project |
| 2 | `Date` | Date (`M/D/YYYY`) | Calendar date of daily aggregate | Parsed cleanly across all 267 rows |
| 3 | `Month` | String | Source month label | Inconsistent format: `22-Feb` vs. `Mar-22` / `Apr-22` |
| 4 | `Forecasted Calls` | Integer | Expected daily call volume | Systematically higher than offered calls (-28.4% overall variance) |
| 5 | `Calls Offered` | Integer | Total inbound calls offered for that Project-Date | Equals `Calls Handled + Calls Abandon` on 267/267 rows |
| 6 | `Calls Handled` | Integer | Calls answered by agents | Always `<= Calls Offered`, `>= 0` |
| 7 | `Calls Handled With in Thrshold` | Integer | Calls answered within SLA wait threshold | **Header typo** (`With in Thrshold`); always `<= Calls Handled` |
| 8 | `Calls Abandon` | Integer | Callers who disconnected before answer | Always `>= 0` |
| 9 | `ASA` | Float | Daily Average Speed of Answer (`Answer Time / Calls Handled`) | Unit not specified in source; matches `Answer Time / Calls Handled` within `1e-4` |
| 10 | `Answer Time` | Float / Integer | Cumulative wait/answer time across all handled calls that day | Used to compute true Volume-Weighted ASA |
| 11 | `Agent Name` | String | Agent label assigned to the daily Project-Date row (16 unique names) | **Granularity caveat:** 1 agent name per daily project aggregate, not per-call logs |

---

## 3. Standardized Processed Schema (`data/processed/salla_call_center_clean.csv`)

Generated via `python analysis/verify_kpis.py --export-clean`. Fixes header typos, standardizes ISO dates/months, and pre-computes row-level KPIs:

| Column | Type | Description |
|:--|:--|:--|
| `Project` | String | `Project A`, `Project B`, or `Project C` |
| `Date` | ISO Date (`YYYY-MM-DD`) | Standardized calendar date |
| `Month` | String (`YYYY-MM`) | Sortable year-month key (`2022-02`, `2022-03`, `2022-04`) |
| `Month_Name` | String | Full English month name (`February`, `March`, `April`) |
| `Day_of_Week` | String | Full weekday name (`Monday` – `Sunday`) |
| `Forecasted_Calls` | Integer | Forecasted daily volume |
| `Calls_Offered` | Integer | Actual offered calls |
| `Calls_Handled` | Integer | Actual handled calls |
| `Calls_Handled_Within_Threshold` | Integer | Typo-corrected threshold count |
| `Calls_Abandoned` | Integer | Abandoned call count |
| `ASA` | Float (6 dp) | Row-level Average Speed of Answer |
| `Answer_Time` | Integer | Cumulative answer time |
| `Agent_Name` | String | Assigned agent label |
| `Handling_Ratio` | Float (6 dp) | `Calls_Handled / Calls_Offered` |
| `Service_Level` | Float (6 dp) | `Calls_Handled_Within_Threshold / Calls_Offered` |
| `Abandonment_Rate` | Float (6 dp) | `Calls_Abandoned / Calls_Offered` |
| `Efficiency` | Float (6 dp) | `Handling_Ratio * Service_Level` |
| `Source_File` | String | Traceability link back to original raw CSV filename |
