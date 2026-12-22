# System Architecture

![Salla Call Center Analytics Architecture](../assets/architecture_diagram.svg)

---

## 1. Dual-Track BI & Verification Architecture

This project combines an **interactive Power BI Business Intelligence solution** with an **automated, zero-dependency Python verification & data-engineering companion layer**:

1. **Raw Data Layer (`data/raw/`):**
   - Three immutable monthly CSV exports (`Feb`, `Mar`, `Apr 2022`) totaling 267 daily project-level records.
2. **Transformation & Cleaning Layer:**
   - **Power BI Track:** Power Query appends the 3 CSV sources, assigns data types, builds the Date hierarchy, and loads the `Sallah Project` table.
   - **Python Track (`analysis/verify_kpis.py`):** Ingests the same raw CSVs, enforces strict schema and mathematical integrity rules, normalizes ISO dates/months and typo-free headers, and writes `data/processed/salla_call_center_clean.csv`.
3. **Semantic & Analytical Layer:**
   - **Power BI Data Model (`dashboard/Salla.pbix`):** Contains 5 model tables inspected via `DiagramLayout`:
     - `Sallah Project` (primary fact table — 267 rows, 11 source columns + derived date/day fields + core KPI measures)
     - `Calls Handled` (What-If scenario measure container)
     - `Calls` (supporting parameter/helper table)
     - `Calls Handled 2` (What-If numeric parameter for handled calls delta)
     - `Calls abondon` (What-If numeric parameter for abandoned calls delta)
   - **Python Analytical Engine:** Independently computes overall, monthly, project, agent, crisis-window (March 1–6), and Weighted vs. Simple ASA metrics, exporting `reports/kpi_summary.json`.
4. **Presentation Layer:**
   - **Interactive Report:** 4 Power BI pages (`Home`, `Overview`, `Why`, `Analysis`).
   - **Executive Deck:** 12-slide presentation (`Salla_Call_Center_Performance_Presentation.pptx`).
   - **Publication-Grade Visuals (`assets/`):** Vector SVGs generated directly from verified CSV totals via `analysis/generate_charts.py`.
5. **Quality Assurance Layer (`tests/test_analytics.py`):**
   - Automated `unittest` suite validating data integrity, KPI parity with Power BI screenshots, What-If boundary safety, clean CSV export, and README link integrity.

---

## 2. Recommended Star-Schema Evolution (Production Roadmap)

For scaling beyond 267 daily aggregate rows to multi-year or interval-level (15/30-minute) call logs, evolve the flat single-fact model into a proper Star Schema:

- **Fact Table:** `Fact_Call_Performance` (`DateKey`, `ProjectKey`, `AgentKey`, `ForecastedCalls`, `CallsOffered`, `CallsHandled`, `CallsWithinThreshold`, `CallsAbandoned`, `AnswerTime`)
- **Dimensions:** `Dim_Date` (dedicated calendar table with `Mark as Date Table`), `Dim_Project`, `Dim_Agent` (with shift, tenure, and skill-group attributes)
- **Measures Table:** Centralized `_Measures` display folder separating Base Aggregations, Ratio KPIs, Time Intelligence, and What-If Scenarios.
