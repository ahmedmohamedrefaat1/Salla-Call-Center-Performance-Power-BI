# KPI Definitions & DAX Methodology

This document defines every Key Performance Indicator (KPI) used in the **Salla Call Center Performance** Power BI dashboard (`dashboard/Salla.pbix`) and verified independently via `analysis/verify_kpis.py`.

---

## 1. Core Operational KPIs

All calculations are grounded in the 267 daily project-level records spanning **February 1, 2022 – April 30, 2022** across Projects A, B, and C.

| KPI | Business Formula | Equivalent DAX Pattern | Verified Value (Feb–Apr 2022) |
|:--|:--|:--|:--|
| **Calls Offered** | $\sum \text{Calls Offered}$ | `SUM('Sallah Project'[Calls Offered])` | **1,744,885** |
| **Calls Handled** | $\sum \text{Calls Handled}$ | `SUM('Sallah Project'[Calls Handled])` | **1,721,842** |
| **Calls Handled Within Threshold** | $\sum \text{Calls Handled With in Thrshold}$ | `SUM('Sallah Project'[Calls Handled With in Thrshold])` | **1,588,884** |
| **Calls Abandoned** | $\sum \text{Calls Abandon}$ | `SUM('Sallah Project'[Calls Abandon])` | **23,043** |
| **Forecasted Calls** | $\sum \text{Forecasted Calls}$ | `SUM('Sallah Project'[Forecasted Calls])` | **2,437,071** |
| **Handling Ratio** | $\frac{\sum \text{Calls Handled}}{\sum \text{Calls Offered}}$ | `DIVIDE(SUM('Sallah Project'[Calls Handled]), SUM('Sallah Project'[Calls Offered]))` | **98.68%** |
| **Service Level (SL)** | $\frac{\sum \text{Calls Handled Within Threshold}}{\sum \text{Calls Offered}}$ | `DIVIDE(SUM('Sallah Project'[Calls Handled With in Thrshold]), SUM('Sallah Project'[Calls Offered]))` | **91.06%** |
| **Abandonment Rate** | $\frac{\sum \text{Calls Abandon}}{\sum \text{Calls Offered}}$ | `DIVIDE(SUM('Sallah Project'[Calls Abandon]), SUM('Sallah Project'[Calls Offered]))` | **1.32%** |
| **Efficiency** | $\text{Handling Ratio} \times \text{Service Level}$ | `[Handling Calls Ratio] * [Service Level]` | **89.86%** |
| **Simple Mean ASA** | $\frac{1}{N} \sum_{i=1}^{N} \text{ASA}_i$ | `AVERAGE('Sallah Project'[ASA])` | **9.22** |
| **Volume-Weighted ASA** | $\frac{\sum \text{Answer Time}}{\sum \text{Calls Handled}}$ | `DIVIDE(SUM('Sallah Project'[Answer Time]), SUM('Sallah Project'[Calls Handled]))` | **14.30** |

> **Identity Check:** Across all 267/267 source records, `Calls Offered = Calls Handled + Calls Abandon`, `Calls Handled Within Threshold <= Calls Handled`, and `ASA = Answer Time / Calls Handled` hold with **0 mismatches**.

---

## 2. Critical Analytical Audit: Simple Mean ASA vs. Volume-Weighted ASA

One of the most important technical findings in this audit is the difference between **Simple Mean ASA** (displayed on the Power BI Overview card) and **Call-Volume-Weighted ASA**:

| Period | Simple Mean ASA (PBIX Card) | Volume-Weighted ASA | Difference |
|:--|--:|--:|--:|
| **February 2022** | 5.78 | 7.83 | +35.5% |
| **March 2022** | 14.43 | 20.75 | +43.8% |
| **April 2022** | 7.05 | 7.98 | +13.2% |
| **Overall (3 Months)** | **9.22** | **14.30** | **+55.1%** |

**Why this happens:** Each CSV row represents one `Project × Date` aggregate. Because Project C has 89 rows (one-third of all rows) with low ASA (mean `5.84`) but carries only **4.5% of total call volume** (78,020 calls), taking a simple unweighted mean of the `ASA` column gives Project C equal weight to Project B (899,756 calls, 51.6% of volume).

**Best-Practice Recommendation:** Use **Volume-Weighted ASA** (`DIVIDE(SUM('Sallah Project'[Answer Time]), SUM('Sallah Project'[Calls Handled]))`) for executive wait-time reporting so high-volume queues are weighted proportionally to caller impact. Both figures are documented transparently throughout this repository.

> **Unit Note:** Source CSVs do not specify whether `ASA` and `Answer Time` are recorded in seconds or another time unit. Values are reported numerically without inventing an unverified unit.

---

## 3. Efficiency Measure Verification

The Power BI Overview page displays `Efficiency by Project` and `Efficiency by Month`. Independent verification confirms the exact formula:

$$\text{Efficiency} = \text{Handling Ratio} \times \text{Service Level}$$

| Slice | Handling Ratio | Service Level | Efficiency (`HR × SL`) | PBIX Rounded Display |
|:--|--:|--:|--:|--:|
| **Project A** | 99.03% | 91.50% | 90.61% | 91% |
| **Project B** | 98.34% | 90.33% | 88.83% | 89% |
| **Project C** | 99.14% | 95.16% | 94.35% | 94% |
| **February** | 99.52% | 94.68% | 94.23% | 94% |
| **March** | 97.85% | 87.06% | 85.19% | 85% |
| **April** | 99.50% | 95.53% | 95.05% | 95% |

---

## 4. What-If Scenario Parameters

The **Analysis** page in `dashboard/Salla.pbix` uses Power BI What-If numeric range parameters (`Calls Handled 2` and `Calls abondon`) to adjust baseline totals and evaluate hypothetical impact on:

- **Handling Ratio Scenario**
- **Service Level Scenario**
- **Abandonment Rate Scenario**

These controls are decision-support simulations and do not alter historical actuals. `analysis/verify_kpis.py` includes `simulate_what_if()` to validate scenario math programmatically with non-negative clamping.
