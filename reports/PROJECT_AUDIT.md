# Project Technical & BI Audit Report

**Project:** Salla Call Center Performance (Power BI + Python Verification)
**Audit Date:** 2026-12-22
**Owner:** Ahmed Mohamed Refaat

---

## 1. Verified Project Inventory (Pre-Transformation Baseline)

| File | Type | Size | Initial Status |
|:--|:--|--:|:--|
| `dashboard/Salla.pbix` | Power BI Desktop Report | 2.66 MB | Valid binary; 4 pages (`Home`, `Overview`, `Why`, `Analysis`), 5 model tables |
| `data/raw/Sallah Call Center Data Base - Feb.csv` | Raw CSV | 6.19 KB | 84 rows, 11 columns |
| `data/raw/Sallah Call Center Data Base - Mar .csv` | Raw CSV | 7.24 KB | 93 rows, 11 columns (trailing space in filename) |
| `data/raw/Sallah Call Center Data Base -Apr.csv` | Raw CSV | 6.65 KB | 90 rows, 11 columns (missing space in filename) |
| `screenshots/home.png` | Screenshot | 1.69 MB | Branded landing page |
| `screenshots/overview.png` | Screenshot | 131.9 KB | Executive KPI overview |
| `screenshots/agent-performance.png` | Screenshot | 122.7 KB | March-filtered agent view (876K calls, 14.43 ASA) |
| `screenshots/what-if-analysis.png` | Screenshot | 59.7 KB | Captured in Power BI editing mode with selection handles |
| `Salla_Call_Center_Performance_Presentation.pptx` | Executive Deck | 4.73 MB | 12 slides; omitted from original README |
| `README.md` | Documentation | 8.51 KB | Contained 5 broken links and outdated LinkedIn URL |

---

## 2. Critical & High-Priority Findings

| ID | Severity | Category | Evidence / Finding | Resolution Status |
|:--|:--|:--|:--|:--|
| **AUD-01** | **Critical** | Broken Documentation & Code Links | Original `README.md` linked to `docs/kpi-definitions.md`, `docs/business-insights.md`, `docs/dashboard-guide.md`, `docs/data-dictionary.md`, and `analysis/verify_kpis.py` — **none existed in the repository**. | **FIXED** — All 5 files created and verified via automated test (`test_readme_relative_links_exist`). |
| **AUD-02** | **High** | Analytical / DAX Accuracy | Overview ASA card uses unweighted row mean (`AVERAGE(ASA)` = `9.22`), understating true Volume-Weighted ASA (`SUM(Answer Time) / SUM(Calls Handled)` = `14.30`) by **55.1%** because low-volume Project C (4.5% of calls) holds 33.3% of rows. | **DOCUMENTED & VERIFIED** in Python pipeline (`verify_kpis.py`), `docs/kpi-definitions.md`, and `assets/monthly_performance_trends.svg`. PBIX DAX update requires Power BI Desktop on Windows. |
| **AUD-03** | **High** | PII / Personal Branding | `Salla_Call_Center_Performance_Presentation.pptx` Slide 12 includes a personal phone/WhatsApp number and an older LinkedIn URL; original `README.md` also used the older LinkedIn URL and omitted GitHub. | **README FIXED** to strict owner identity; PPTX Slide 12 flagged in `reports/SECURITY_REVIEW.md` for manual edit before public upload (binary `.pptx` preserved safely). |
| **AUD-04** | **Medium** | Data Visualization Best Practices | Overview page uses pie charts for `Efficiency by Project` (`94%`, `91%`, `89%`) and `Efficiency by Month` (`95%`, `94%`, `85%`), normalizing independent rates into parts of 100% (`34.46%`, `33.1%`, `32.44%`). | **MITIGATED** via bar-chart replacement (`assets/project_comparison.svg`) and documented in `docs/dashboard-guide.md`; PBIX edit requires Power BI Desktop. |
| **AUD-05** | **Medium** | UI / Copy Polish in PBIX | Typos in Power BI visuals: `"Handlilng Ratio"` and `"Calls abondon"` on What-If page; `"Analysis If"` button on Home page; What-If screenshot captured in editing view with selection handles; Agent screenshot filtered to March without explicit caption in UI. | **DOCUMENTED** in `docs/dashboard-guide.md` and `README.md`. PBIX binary edits require Power BI Desktop. |
| **AUD-06** | **Low** | Raw Data Structural Quirks | Column typo `Calls Handled With in Thrshold`; inconsistent `Month` format (`22-Feb` vs. `Mar-22`/`Apr-22`); inconsistent CSV filenames (`Sallah`, extra/missing spaces). | **FIXED IN PROCESSED LAYER** — Raw CSVs preserved for PBIX compatibility; standardized clean dataset exported to `data/processed/salla_call_center_clean.csv`. |
| **AUD-07** | **Low** | Repository Hygiene | No `.gitignore`, no automated test suite, no structured `docs/` or `reports/`. | **FIXED** — Full structure, `.gitignore`, and `tests/test_analytics.py` implemented. |

---

## 3. Data Integrity Audit Summary

All 267 raw records passed **100% mathematical verification**:
- Missing / null values: **0**
- Duplicate `(Project, Date)` keys: **0**
- Negative numeric values: **0**
- `Calls Offered != Calls Handled + Calls Abandon`: **0**
- `Calls Handled Within Threshold > Calls Handled`: **0**
- `|ASA - (Answer Time / Calls Handled)| > 1e-4`: **0**
