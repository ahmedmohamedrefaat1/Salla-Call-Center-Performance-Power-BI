# Testing & Verification Report

This report records actual test executions against the final repository state.

---

## 1. Automated Verification Suite (`tests/test_analytics.py`)

**Command:** `python -m unittest discover -s tests -v`
**Environment:** Windows, Python 3.12.10 (standard library only)

| # | Test Case | What It Verifies | Status |
|--:|:--|:--|:--|
| 1 | `test_raw_file_count_and_record_count` | Exactly 3 raw CSV files loaded, 267 total records | **PASS** |
| 2 | `test_data_integrity_passes_zero_errors` | 0 nulls, 0 duplicates, 0 negatives, 0 `Offered != Handled + Abandoned`, 0 `Threshold > Handled`, 0 `ASA != Answer Time / Handled`, 89 unique dates, 3 projects, 16 agents, detects `22-Feb` format quirk | **PASS** |
| 3 | `test_overall_kpis_match_power_bi_overview` | Exact parity with Power BI Overview KPIs (`1,744,885` offered, `98.68%` HR, `91.06%` SL, `1.32%` AR, `9.22` Simple ASA) + `14.30` Weighted ASA | **PASS** |
| 4 | `test_monthly_kpis_and_march_concentration` | Feb/Mar/Apr volumes, March `18,802` abandoned (`81.60%`), March SL `87.06%`, Simple ASA `14.43`, Weighted ASA `20.75`, Efficiency `85.19%` | **PASS** |
| 5 | `test_project_level_kpis_and_efficiency_parity` | Project B `14,942` abandoned (`64.84%`), exact rounded Efficiency parity with Power BI pie visuals (`91%`, `89%`, `94%`) | **PASS** |
| 6 | `test_march_1_to_6_crisis_window` | 18 records, `13,659` abandoned (`59.28%` of 3-mo, `72.65%` of March), SL `56.87%`, Weighted ASA `73.42` | **PASS** |
| 7 | `test_what_if_simulation_and_bounds` | Zero-delta baseline parity, improvement directionality, and lower-bound clamping at 0 for extreme negative deltas | **PASS** |
| 8 | `test_clean_csv_export` | Standardized CSV export contains 267 rows, typo-corrected `Calls_Handled_Within_Threshold`, ISO `Date`, and `YYYY-MM` `Month` | **PASS** |
| 9 | `test_readme_relative_links_exist` | Every relative markdown link and image path in `README.md` resolves to an existing file in the repository | **PASS** |

---

## 2. CLI & Artifact Generation Checks

| Command | Exit Code | Verified Output |
|:--|--:|:--|
| `python analysis/verify_kpis.py --export-clean --export-json --strict` | `0` | Passed strict validation (`0` errors); generated `data/processed/salla_call_center_clean.csv` (267 rows) and `reports/kpi_summary.json` |
| `python analysis/generate_charts.py` | `0` | Generated all 4 valid SVG files in `assets/` (`monthly_performance_trends.svg`, `daily_crisis_timeline.svg`, `project_comparison.svg`, `architecture_diagram.svg`) |

---

## 3. External Verification Boundaries (Documented Limitations)

- **Power BI Desktop Interactive Refresh:** Power BI Desktop UI interaction and `.pbix` binary editing cannot be executed headlessly in this terminal environment. Instead, `dashboard/Salla.pbix` was structurally audited via its internal `Report/Layout` and `DiagramLayout` JSON manifests, and every displayed KPI on the captured screenshots was mathematically cross-verified against the raw CSVs with 100% parity.
