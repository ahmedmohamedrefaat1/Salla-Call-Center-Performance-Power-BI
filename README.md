<div align="center">

# Salla Call Center Performance
### From 1.74 million calls to actionable service insights — built with Power BI

**98.68% of calls handled. Yet 81.6% of all abandoned calls occurred in just one month.**

*What happens to response times, service levels, and customer experience when call demand peaks?*

**Power BI** · **Power Query** · **DAX** · **KPI Analytics** · **Agent Performance** · **What-If Analysis**

[Explore the Dashboard](#explore-the-dashboard) · [Key Findings](#key-business-findings) · [Open the PBIX](#run-the-power-bi-project) · [Data & Methodology](#data-model--kpi-methodology)

</div>

![Executive overview of Salla Call Center Performance Dashboard](screenshots/overview.png)

## The challenge: a great headline KPI can hide a difficult month

A call center can report strong overall handling performance and still experience serious pressure in specific periods. This project brings together **demand, answered calls, service-level achievement, abandonment, speed of answer, and agent-level patterns** in one interactive Power BI experience.

The goal was not just to display call counts; it was to make it easier to spot **when service performance changes, which metrics move together, and which operational scenarios deserve investigation**.

## Performance snapshot

| Metric | Value | Context |
|:--|--:|:--|
| **Calls offered** | **1,744,885** | February–April 2022 |
| **Calls handled** | **1,721,842** | 98.68% handling ratio |
| **Service level** | **91.06%** | Calls handled within threshold / calls offered |
| **Abandonment rate** | **1.32%** | 23,043 abandoned calls / calls offered |
| **Average Speed of Answer (ASA)** | **9.22** | Simple average of source ASA values; unit not specified |
| **Forecasted calls** | **2,437,071** | Aggregate of source forecast values |

*Calculated from the included CSV files to two decimal places. The Overview page displays rounded versions of the corresponding KPIs.*

## Key business findings

### 01 / One month accounted for most abandoned calls

**March contributed 18,802 of 23,043 abandoned calls — 81.6% of the three-month total.** The monthly abandonment rate reached **2.15%**, versus **0.48% in February** and **0.50% in April**.

**Business implication:** investigate peak-period staffing, queue configuration, and routing before applying the same interventions across every month. The data shows a concentration of abandonment, not its root cause.

### 02 / Higher call volume coincided with a slower answer experience

March registered **876,199 offered calls**, versus **446,217 in February** and **422,469 in April**. The displayed average ASA was **14.43 in March**, compared with **5.78** and **7.05** in those months, respectively.

**Business implication:** monitor demand and response-time trends together when planning capacity. The observed association should not be treated as proof of causation.

### 03 / The overall service level masks monthly variation

The three-month service level was **91.06%**, but the monthly view ranged from **87.06% in March** to **95.53% in April** (and **94.68% in February**).

**Business implication:** assess service-level consistency over time, not only a single rolled-up KPI.

### 04 / Agent-level results offer a starting point for investigation

The agent view compares **average ASA and abandoned-call volume by agent**. Differences are visible, but raw values are not sufficient to rank people fairly without considering workload, queue mix, shifts, and call complexity.

**Business implication:** use the comparison to guide deeper analysis and targeted coaching discussions rather than to make unsupported individual performance claims.

> **Insight ≠ confirmed cause.** These findings describe patterns in the dataset. Recommendations are potential actions, not measured outcomes.

## Explore the dashboard

### 01 — Home: a branded navigation experience

A purpose-built landing page introduces the call center analytics solution and guides users into the report.

<details>
<summary><strong>See home screen</strong></summary>

![Salla Call Center Home](screenshots/home.png)

</details>

### 02 — Overview: monitor the health of operations

The executive view combines **Handling Ratio, Service Level, Abandonment Rate, ASA**, and the monthly comparison of **forecasted vs. offered calls**. It also visualizes monthly ASA and project/month efficiency summaries.

![Salla Call Center KPI Overview](screenshots/overview.png)

### 03 — Why: investigate agent-level performance

Compare average response speed and abandonment counts across agents, with supporting headline KPIs. This view helps identify **which patterns merit a closer look**.

![Agent performance analysis](screenshots/agent-performance.png)

### 04 — Analysis: explore What-If scenarios

The interactive Power BI report includes What-If controls for **Calls Handled** and **Calls Abandoned** to explore how hypothetical adjustments could change the displayed KPIs.

The scenario page is a decision-support exploration tool: **scenario outputs are not forecasts or realized improvements**. The report file provides the interactive experience.

<details>
<summary><strong>See What-If page preview (captured in Power BI editing view)</strong></summary>

![What-If analysis editing-view screenshot](screenshots/what-if-analysis.png)

</details>

## How it was built

| Layer | Implementation |
|:--|:--|
| **Source data** | Three monthly CSV files, each containing call-center records and agent-level fields |
| **Preparation** | Power Query for data cleaning and shaping |
| **Analytics** | DAX measures and KPI calculations in Power BI |
| **Reporting** | Interactive Overview and agent-level visualizations |
| **Scenario exploration** | What-If controls for handled and abandoned calls |
| **User experience** | Branded landing page, navigation controls, and KPI-first layouts |

## Data model & KPI methodology

The repository contains **267 source records** from **February, March, and April 2022** across Projects A, B, and C. The original 11-column CSV files are preserved under `data/raw/`.

The summary metrics above were independently recalculated from the source CSV files using the following definitions:

- **Handling Ratio** = Calls Handled ÷ Calls Offered
- **Service Level** = Calls Handled Within Threshold ÷ Calls Offered
- **Abandonment Rate** = Calls Abandon ÷ Calls Offered
- **ASA displayed in the overview** = Arithmetic mean of source `ASA` values

For calculation details and interpretation notes, see [KPI Definitions](docs/kpi-definitions.md) and [Business Insights](docs/business-insights.md). The helper script [verify_kpis.py](analysis/verify_kpis.py) reproduces the summary calculations from the original CSV files using only Python's standard library.

## Repository contents

```text
Salla-Call-Center-Performance-PowerBI/
├── README.md
├── dashboard/
│   └── Salla.pbix
├── data/
│   └── raw/
│       ├── Sallah Call Center Data Base - Feb.csv
│       ├── Sallah Call Center Data Base - Mar .csv
│       └── Sallah Call Center Data Base -Apr.csv
├── screenshots/
│   ├── home.png
│   ├── overview.png
│   ├── agent-performance.png
│   └── what-if-analysis.png
├── docs/
│   ├── business-insights.md
│   ├── dashboard-guide.md
│   ├── data-dictionary.md
│   └── kpi-definitions.md
└── analysis/
    └── verify_kpis.py
```

## Run the Power BI project

1. Download or clone this repository.
2. Open **`dashboard/Salla.pbix`** with **Power BI Desktop**.
3. Explore the Overview, Why, and Analysis pages, and interact with the report's controls.
4. If Power BI requests access to CSV sources, update the file paths to the corresponding files in **`data/raw/`** via data source settings / Power Query, then refresh.
5. Optionally, run `python analysis/verify_kpis.py` to validate the CSV-derived summary KPIs.

## What this project demonstrates

**Power Query transformation · DAX KPI design · Power BI visualization · Service operations analysis · Agent-level drill-down · Interactive scenario exploration · Business storytelling**

---

<div align="center">

### Let's connect

Interested in **Power BI**, **business intelligence**, or turning operational data into decisions?

[**Connect on LinkedIn**](https://www.linkedin.com/in/ahmed-mohamed-refaat-642064330)

</div>
