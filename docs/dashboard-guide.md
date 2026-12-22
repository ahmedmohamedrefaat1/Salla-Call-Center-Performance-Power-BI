# Power BI Dashboard Guide

This guide explains the structure, visuals, navigation, and setup of **`dashboard/Salla.pbix`**.

---

## 1. Report Pages Overview

The Power BI report contains **4 interactive pages** (`Home`, `Overview`, `Why`, and `Analysis`) built on a unified 267-row model (`Sallah Project`) plus What-If parameter tables.

### Page 1 — Home (`screenshots/home.png`)
- **Purpose:** Branded landing page using Salla's emerald/dark-teal visual identity.
- **Navigation:** Action buttons route users directly into the **Overview** and **What-If Analysis** pages.
- **UX Audit Note:** The second navigation button is labeled `"Analysis If"`; renaming it to `"What-If Analysis"` in Power BI Desktop is recommended for clarity.

### Page 2 — Overview (`screenshots/overview.png`)
- **Purpose:** Executive operational health monitor.
- **KPI Cards:**
  - `Handling Ratio` (`98.7%` / exact `98.68%`)
  - `Service level` (`91.1%` / exact `91.06%`)
  - `Abandonment Rate` (`1.3%` / exact `1.32%`)
  - `ASA` (`9.22` — Simple Mean ASA; see `docs/kpi-definitions.md` for Weighted ASA = `14.30`)
- **Charts:**
  - **Line Chart:** `Sum of Forecasted Calls` vs. `Sum of Calls Offered` by Month.
  - **Column Chart:** `Average of ASA by Month` (drillable to `Day Name`).
  - **Pie Charts:** `Efficiency by Project` (`94%`, `91%`, `89%`) and `Efficiency by Month` (`95%`, `94%`, `85%`).
- **Interactive Controls:** Left-rail navigation icons (Home, Overview, Why, Filter panel toggle) plus slicers for `Agent Name`, `Month`, and `Project`.
- **UX Audit Note:** Pie charts normalize independent percentages (`94%`, `91%`, `89%`) into slices summing to 100% (`34.46%`, `33.1%`, `32.44%`). Replacing these with horizontal bar charts (as demonstrated in `assets/project_comparison.svg`) improves visual accuracy.

### Page 3 — Why (`screenshots/agent-performance.png`)
- **Purpose:** Agent-level diagnostic drill-down.
- **Visuals:**
  - **Bar Chart:** `Average of ASA by Agent Name`.
  - **Funnel Chart:** `Sum of Calls Abandon by Agent Name`.
  - **Supporting KPI Cards:** `Total Calls`, `ASA`, `Handling Ratio`, and `Abandonment Rate`.
- **Screenshot Context Note:** The captured screenshot (`screenshots/agent-performance.png`) reflects a **March-filtered view** (`876K` Total Calls, `14.43` ASA, `97.9%` Handling Ratio, `2.1%` Abandonment Rate). Clearing the March filter shows all three months (`1.74M` calls).

### Page 4 — Analysis (`screenshots/what-if-analysis.png`)
- **Purpose:** Interactive What-If scenario exploration without modifying historical actuals.
- **Controls:** Numeric parameter slicers for `Calls Handled` and `Calls abondon`.
- **Dynamic KPI Cards:** `Handling Ratio`, `Service Level`, and `Abandonment Rate` recalculate live as sliders move.
- **UX Audit Notes:**
  1. Fix minor label typos in Power BI Desktop: `"Handlilng Ratio"` → `"Handling Ratio"` and `"Calls abondon"` → `"Calls Abandoned"`.
  2. Re-capture screenshot in Power BI Reading/View mode so visual selection handles are not visible.

---

## 2. How to Open & Refresh in Power BI Desktop

1. Install **Power BI Desktop** (Windows, free from Microsoft).
2. Open `dashboard/Salla.pbix`.
3. If prompted to locate the CSV files, go to **Transform data → Data source settings → Change Source** and point each query to the corresponding CSV file inside `data/raw/`.
4. Click **Close & Apply** and **Refresh** to reload all 267 records.
