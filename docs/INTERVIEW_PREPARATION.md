# Technical Interview Preparation Guide

This guide prepares **Ahmed Mohamed Refaat** to present and defend every technical, analytical, and architectural decision in the **Salla Call Center Performance** project during BI, Data Analyst, and Analytics Engineering interviews.

---

## 1. Architecture & Data Modeling Questions

### Q1: Walk me through the end-to-end architecture of this project.
**Model Answer:**
"The project follows a dual-track architecture. On the BI track, three monthly raw CSV files (`Feb`, `Mar`, `Apr 2022`, totaling 267 daily project-level rows) are ingested and unified in Power Query into the `Sallah Project` table inside `dashboard/Salla.pbix`, where DAX measures power four pages: `Home`, `Overview`, `Why` (Agent Diagnostics), and `Analysis` (What-If Simulator). On the engineering and QA track, I built a zero-dependency Python verification pipeline (`analysis/verify_kpis.py`) and `unittest` suite (`tests/test_analytics.py`) that independently validate every mathematical identity across all 267 rows, export a typo-free standardized CSV to `data/processed/`, and cross-check Power BI KPIs."

### Q2: How is the Power BI data model structured, and how would you redesign it for production scale?
**Model Answer:**
"Currently, `Salla.pbix` uses a single main fact table (`Sallah Project`) plus disconnected What-If parameter tables (`Calls Handled 2`, `Calls abondon`) and measure containers (`Calls Handled`, `Calls`). For 267 rows this performs instantaneously, but for production scale—say multi-year 15-minute interval logs—I would refactor it into a **Star Schema**: a central `Fact_Call_Performance` table connected via integer surrogate keys to dedicated `Dim_Date` (marked as Date Table to disable Auto Date/Time bloat), `Dim_Project`, and `Dim_Agent` dimensions, with all DAX organized in a dedicated `_Measures` table."

---

## 2. DAX, KPI & Analytical Rigor Questions

### Q3: Why is there a difference between Simple Mean ASA (9.22) and Volume-Weighted ASA (14.30) in your audit?
**Model Answer:**
"Each row in the dataset is a daily aggregate for one project (`Project A`, `B`, or `C`). Project C has 89 rows—one-third of the dataset—with very fast ASA (~5.84), yet it only carries 4.5% of total call volume. Taking `AVERAGE(ASA)` weights a 100-call day on Project C equally with a 20,000-call day on Project B, pulling the headline down to 9.22. When you compute true Volume-Weighted ASA using `DIVIDE(SUM('Sallah Project'[Answer Time]), SUM('Sallah Project'[Calls Handled]))`, you get 14.30 (+55.1%). In production executive reporting, weighted ASA should always be used so high-volume caller pain is never hidden."

### Q4: How is `Efficiency` calculated in your Overview page, and why did you critique the pie charts?
**Model Answer:**
"Efficiency is `Handling Ratio × Service Level` (e.g., for Project B: `98.34% × 90.33% = 88.83%`, displayed as `89%`). During my visual audit, I noted that placing independent percentage rates (`94%`, `91%`, `89%`) into a pie chart forces Power BI to normalize them into slices summing to 100% (`34.46%`, `33.1%`, `32.44%`), which is visually misleading because those percentages are not parts of a whole. A horizontal bar chart (which I built in `assets/project_comparison.svg`) is far more accurate for comparing rates across categories."

### Q5: How does your What-If Analysis work in Power BI?
**Model Answer:**
"It uses Power BI numeric range What-If parameters (`GENERATESERIES` tables disconnected from the fact table) bound to slicers for `Calls Handled` and `Calls Abandoned`. Scenario DAX measures read `SELECTEDVALUE()` from each parameter and apply those adjustments to baseline totals to recalculate Handling Ratio, Service Level, and Abandonment Rate dynamically without touching historical actuals. In `verify_kpis.py`, I also implemented `simulate_what_if()` with lower-bound clamping at 0 to prevent negative call counts in edge cases."

---

## 3. Business Storytelling & Data Quality Questions

### Q6: What is the single most actionable business finding from this dataset?
**Model Answer:**
"Headline numbers look strong—98.68% handling ratio and 1.32% abandonment across 1.74M calls—but **59.3% of all quarterly abandonment (13,659 of 23,043 calls) happened in just 6 days: March 1–6**, where Service Level collapsed to 56.87% and Weighted ASA hit 73.42. Even more telling, on March 24 Project B absorbed its highest volume day of the entire quarter (30,381 calls) with only 2.47% abandonment. That tells leadership to audit what specific operational event or staffing gap hit March 1–6 rather than over-hiring uniformly across the quarter."

### Q7: Why did you warn against ranking agents using the Agent Performance page?
**Model Answer:**
"Because of data granularity. The dataset has 267 rows—one per `Project × Date`—with one `Agent Name` assigned per daily project aggregate. For example, 67.7% of Huda's 3-month abandoned calls (3,101 out of 4,582) came from a single crisis day (`2022-03-05`, Project B). Ranking individuals on raw totals without normalizing for queue volume, shift timing, and crisis-day exposure would be statistically unfair and operationally harmful."

### Q8: What data quality issues did you find in the raw CSVs, and how did you handle them?
**Model Answer:**
"All 267 rows passed 100% mathematical integrity (`Offered == Handled + Abandoned`, `Within Threshold <= Handled`, `ASA == Answer Time / Handled`, 0 nulls, 0 duplicates). However, I caught three structural quirks: (1) a column typo (`Calls Handled With in Thrshold`), (2) inconsistent month formatting (`22-Feb` in February vs. `Mar-22`/`Apr-22`), and (3) inconsistent filenames (`Sallah` vs. `Salla`, trailing space in `Mar .csv`, missing space in `-Apr.csv`). Rather than mutating `data/raw/` and breaking Power BI source paths, I preserved the raw files untouched and built `verify_kpis.py --export-clean` to produce a standardized, ISO-dated dataset in `data/processed/`."

---

## 4. Key Areas to Know Cold Before Presenting

1. **Exact Numbers:** `1,744,885` offered, `1,721,842` handled (`98.68%`), `91.06%` SL, `23,043` abandoned (`1.32%`), March = `81.6%` of abandonment, March 1–6 = `59.3%`, Project B = `64.8%` of abandonment, Simple ASA = `9.22` vs. Weighted ASA = `14.30`.
2. **March-Filtered Screenshot:** Know that `screenshots/agent-performance.png` shows the March-filtered state (`876K` calls, `14.43` ASA).
3. **Honest Boundaries:** Be transparent about what the data *cannot* prove (root cause of March 1–6, ASA time unit, intraday interval curves). Recruiters value analytical honesty far more than over-claiming.
