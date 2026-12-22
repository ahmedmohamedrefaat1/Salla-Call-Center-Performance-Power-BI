<div align="center">

# Salla Call Center Performance Analytics
### End-to-End Power BI Dashboard, Operational Diagnostics & Automated Python KPI Verification

**1.74 million calls analyzed · 98.68% handled · 81.6% of all abandoned calls concentrated in March — with 59.3% occurring in just 6 days (March 1–6).**

![Power BI](https://img.shields.io/badge/Power%20BI-Desktop-F2C811?style=flat-square&logo=powerbi&logoColor=black)
![DAX](https://img.shields.io/badge/DAX-KPI%20Modeling-004D5A?style=flat-square)
![Power Query](https://img.shields.io/badge/Power%20Query-ETL-0D7A8A?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.10%2B%20Stdlib-3776AB?style=flat-square&logo=python&logoColor=white)
![Tests](https://img.shields.io/badge/Automated%20Tests-Verified-2ED1A2?style=flat-square)

[Executive Overview](#executive-performance-snapshot) · [Key Findings](#key-business-findings) · [Dashboard Tour](#interactive-power-bi-dashboard) · [Architecture](#system-architecture) · [Quick Start & Testing](#installation-usage--verification)

</div>

---

![Executive overview of Salla Call Center Performance Dashboard](screenshots/overview.png)

## Project Overview & Problem Statement

Headline call center KPIs frequently mask localized operational breakdowns. Across February–April 2022, Salla Call Center achieved a strong overall **98.68% Handling Ratio** and **91.06% Service Level** across **1,744,885 offered calls**. However, monthly and daily drill-downs expose a sharp service collapse: **March alone accounted for 81.6% of all abandoned calls (18,802 of 23,043)**, and a single **6-day crisis window (March 1–6)** generated **59.3% of all three-month abandonment (13,659 calls)**.

This project delivers:
1. **An interactive 4-page Power BI solution** (`dashboard/Salla.pbix`) covering branded navigation, executive KPI monitoring, agent-level diagnostics, and What-If scenario exploration.
2. **An executive 12-slide presentation** (`Salla_Call_Center_Performance_Presentation.pptx`) translating analytical findings into leadership recommendations.
3. **A zero-dependency Python verification & data-engineering suite** (`analysis/verify_kpis.py`, `analysis/generate_charts.py`, and `tests/test_analytics.py`) that independently validates all 267 source records, exports a standardized clean dataset, audits Simple vs. Volume-Weighted ASA, and enforces automated regression tests.

---

## Executive Performance Snapshot

| Metric | Verified Value | Formula / Context |
|:--|--:|:--|
| **Calls Offered** | **1,744,885** | February 1 – April 30, 2022 (267 records, 89 days, Projects A–C) |
| **Calls Handled** | **1,721,842** | **98.68%** Handling Ratio (`Handled / Offered`) |
| **Service Level (SLA)** | **91.06%** | **1,588,884** calls handled within threshold (`Within Threshold / Offered`) |
| **Abandonment Rate** | **1.32%** | **23,043** abandoned calls (`Abandoned / Offered`) |
| **Efficiency (`HR × SL`)** | **89.86%** | Composite operational efficiency (`Handling Ratio × Service Level`) |
| **Simple Mean ASA** | **9.22** | Unweighted mean of 267 daily rows (displayed on Power BI Overview card) |
| **Volume-Weighted ASA** | **14.30** | `SUM(Answer Time) / SUM(Calls Handled)` (**+55.1%** vs. unweighted mean) |
| **Forecasted Calls** | **2,437,071** | Aggregate forecast (**-28.40%** actual vs. forecast variance) |

> **Transparency Note:** Source CSVs do not specify the time unit for `ASA` and `Answer Time`; values are reported numerically without assuming an unverified unit.

---

## Key Business Findings

![Monthly Demand vs Forecast and Weighted vs Simple ASA](assets/monthly_performance_trends.svg)

### 1. Six Days (March 1–6) Accounted for 59.3% of All 3-Month Abandonment
- **March** generated **876,199 offered calls** (50.2% of quarterly volume) and **18,802 abandoned calls** (81.6% of total abandonment, **2.15%** rate vs. **0.48%** in Feb and **0.50%** in Apr).
- Narrowing further, **March 1–6 (just 6 days / 18 rows)** produced **13,659 abandoned calls (59.3% of the 3-month total, 72.7% of March)**, dropping Service Level to **56.87%** and driving Volume-Weighted ASA to **73.42**.
- Notably, on **March 24 (Project B)**, the center absorbed its single highest volume day (**30,381 offered calls**) with only **2.47% abandonment (751 calls)** — proving that the March 1–6 crisis was an acute, localized operational disruption rather than a simple volume ceiling.

![Daily Abandoned Calls Timeline — March 1–6 Crisis Window](assets/daily_crisis_timeline.svg)

### 2. Project B Absorbs 51.6% of Volume but Suffers 64.8% of Abandonment
- **Project B** handled **899,756 offered calls** (51.6% share) yet incurred **14,942 abandoned calls** (**64.8%** of all abandonment, **1.66%** abandonment rate, **15.86** Weighted ASA).
- **Project A** handled **767,109 calls** (44.0% share) with **7,433 abandoned** (0.97% rate, 13.35 Weighted ASA).
- **Project C** handled **78,020 calls** (4.5% share) with **668 abandoned** (0.86% rate, 5.91 Weighted ASA).

![Project-Level Performance Comparison](assets/project_comparison.svg)

### 3. Unweighted ASA Masks Caller Wait Experience by 55%
- Because Project C accounts for one-third of all rows (89/267) despite carrying only **4.5% of call volume**, taking a simple average of row-level `ASA` pulls the reported headline down to **9.22** (`14.43` in March).
- Weighting by handled call volume (`SUM(Answer Time) / SUM(Calls Handled)`) reveals true caller wait experience at **14.30** overall (**20.75** in March). See [KPI Definitions](docs/kpi-definitions.md) for the complete mathematical audit.

### 4. Agent-Level Metrics Must Be Normalized for Crisis-Day Assignment
- Each row is a `Project × Date` aggregate assigned to one `Agent Name` (16 unique agents). Consequently, raw agent totals are heavily skewed by crisis-day assignment (e.g., **67.7%** of Huda's 3-month abandoned calls occurred on a single day: `2022-03-05`, Project B).
- **Implication:** Use agent views to guide coaching and workload investigations, never for unnormalized individual ranking.

For full operational recommendations, see [Business Insights](docs/business-insights.md).

---

## Interactive Power BI Dashboard

The Power BI workbook (`dashboard/Salla.pbix`) provides four interactive pages. See [Dashboard Guide](docs/dashboard-guide.md) for full interaction notes and audit findings.

| Page | Purpose | Preview |
|:--|:--|:--|
| **01 — Home** | Branded landing experience with one-click navigation | <details><summary>View Home</summary><img src="screenshots/home.png" alt="Home Page"/></details> |
| **02 — Overview** | Executive KPIs, Forecast vs. Offered trend, ASA by month, Project & Month Efficiency | Shown at top ([overview.png](screenshots/overview.png)) |
| **03 — Why** | Agent-level ASA & Abandonment drill-down (screenshot shows March-filtered view: 876K calls, 14.43 ASA) | <details><summary>View Agent Performance</summary><img src="screenshots/agent-performance.png" alt="Agent Performance"/></details> |
| **04 — Analysis** | Interactive What-If parameter sliders for `Calls Handled` and `Calls Abandoned` | <details><summary>View What-If Analysis</summary><img src="screenshots/what-if-analysis.png" alt="What-If Analysis"/></details> |

---

## System Architecture

![End-to-End BI and Verification Architecture](assets/architecture_diagram.svg)

- **BI Layer:** Power BI Desktop, Power Query (M), DAX KPI & What-If measures.
- **Verification & Data Engineering Layer:** Python 3.10+ (standard library only — zero external dependencies) providing schema validation, mathematical identity checks across all 267 rows, standardized CSV export (`data/processed/salla_call_center_clean.csv`), automated SVG visualization generation, and `unittest` regression testing.
- Detailed architecture notes: [ARCHITECTURE.md](docs/ARCHITECTURE.md).

---

## Project Structure

```text
Salla-Call-Center-Performance-Power-BI/
├── README.md
├── .gitignore
├── Salla_Call_Center_Performance_Presentation.pptx
├── dashboard/
│   └── Salla.pbix
├── data/
│   ├── raw/
│   │   ├── Sallah Call Center Data Base - Feb.csv
│   │   ├── Sallah Call Center Data Base - Mar .csv
│   │   └── Sallah Call Center Data Base -Apr.csv
│   └── processed/
│       └── salla_call_center_clean.csv
├── analysis/
│   ├── verify_kpis.py
│   └── generate_charts.py
├── tests/
│   └── test_analytics.py
├── assets/
│   ├── architecture_diagram.svg
│   ├── daily_crisis_timeline.svg
│   ├── monthly_performance_trends.svg
│   └── project_comparison.svg
├── screenshots/
│   ├── home.png
│   ├── overview.png
│   ├── agent-performance.png
│   └── what-if-analysis.png
├── docs/
│   ├── ARCHITECTURE.md
│   ├── business-insights.md
│   ├── dashboard-guide.md
│   ├── data-dictionary.md
│   ├── kpi-definitions.md
│   ├── GITHUB_PUBLICATION.md
│   ├── LINKEDIN_PUBLICATION.md
│   └── INTERVIEW_PREPARATION.md
└── reports/
    ├── PROJECT_AUDIT.md
    ├── IMPLEMENTATION_REPORT.md
    ├── PERFORMANCE_REPORT.md
    ├── SECURITY_REVIEW.md
    ├── TESTING_REPORT.md
    ├── FINAL_DELIVERY_REPORT.md
    └── kpi_summary.json
```

---

## Installation, Usage & Verification

### 1. Explore the Power BI Dashboard
1. Clone or download this repository.
2. Open **`dashboard/Salla.pbix`** in **Power BI Desktop** (Windows).
3. If prompted for CSV paths, go to **Transform data → Data source settings** and update the file paths to **`data/raw/`**, then refresh.

### 2. Run the Python KPI Verification & Cleaning Pipeline
Requires **Python 3.10+** (no `pip install` needed — uses only the Python standard library):

```bash
# Verify all 267 records, print full KPI report, and export clean CSV + JSON summary
python analysis/verify_kpis.py --export-clean --export-json --strict

# Regenerate all SVG data visualizations and architecture diagram from raw CSVs
python analysis/generate_charts.py

# Run the complete automated verification test suite
python -m unittest discover -s tests -v
```

---

## Known Limitations & Future Improvements

- **Granularity:** Source files contain daily `Project × Date` aggregates (267 rows) rather than individual call-detail records (CDRs) or 15/30-minute intervals, preventing intraday staffing curve analysis.
- **ASA Unit:** Source data does not explicitly declare the time unit for `ASA` / `Answer Time`.
- **PBIX UI Refinements:** Minor visual polish items identified in our audit (replacing pie charts with bar charts, updating Overview ASA to Volume-Weighted ASA, fixing `"Handlilng Ratio"` / `"Calls abondon"` labels on the What-If page, and re-capturing What-If in View mode) require Power BI Desktop on Windows to edit the `.pbix` binary. Full details are documented in [PROJECT_AUDIT.md](reports/PROJECT_AUDIT.md).

---

## Author & Portfolio

**Ahmed Mohamed Refaat**

- **GitHub:** [github.com/ahmedmohamedrefaat1](https://github.com/ahmedmohamedrefaat1)
- **LinkedIn:** [linkedin.com/in/ahmedmohamedrefaat1](https://www.linkedin.com/in/ahmedmohamedrefaat1/)
