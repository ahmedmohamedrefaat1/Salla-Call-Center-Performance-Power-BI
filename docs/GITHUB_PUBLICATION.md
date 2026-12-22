# GitHub Publication Package

Prepared for **Ahmed Mohamed Refaat** (`https://github.com/ahmedmohamedrefaat1/`).

> **Safety Note:** No remote GitHub repository was created or pushed automatically. All files are staged locally and ready for publication once authorized.

---

## 1. Repository Metadata

- **Recommended Repository Name:** `salla-call-center-performance-powerbi`
- **Target URL:** `https://github.com/ahmedmohamedrefaat1/salla-call-center-performance-powerbi`
- **Short Description (under 160 chars):**
  `End-to-end Salla Call Center Power BI dashboard (1.74M calls) with DAX KPIs, What-If analysis, and a zero-dependency Python verification & testing suite.`
- **GitHub Topics / Tags:**
  `power-bi`, `dax`, `power-query`, `business-intelligence`, `data-analytics`, `call-center-analytics`, `kpi-dashboard`, `what-if-analysis`, `python`, `data-validation`, `portfolio-project`
- **Recommended License:** **MIT License** (permissive, recruiter-friendly standard for portfolio analytics projects; add a `LICENSE` file via GitHub UI or locally before pushing).

---

## 2. Recommended Clean Git Initialization & Commit Sequence

Because this workspace does not currently have a `.git` directory, run the following commands locally when ready to publish:

```bash
git init -b main
git add .gitignore README.md dashboard/ data/ screenshots/ Salla_Call_Center_Performance_Presentation.pptx
git commit -m "feat: add Salla Call Center Power BI dashboard, raw datasets, screenshots, and executive deck"

git add analysis/ tests/ assets/
git commit -m "feat: add Python KPI verification pipeline, SVG chart generator, and automated test suite"

git add docs/ reports/
git commit -m "docs: add KPI definitions, data dictionary, architecture, audit reports, and portfolio materials"

# Add remote and push when authorized:
# git remote add origin https://github.com/ahmedmohamedrefaat1/salla-call-center-performance-powerbi.git
# git push -u origin main
```

---

## 3. Release Notes Draft (`v1.0.0`)

**Title:** `v1.0.0 — Production-Ready Power BI Dashboard & Verified Analytics Suite`

- **Power BI Report (`dashboard/Salla.pbix`):** 4 interactive pages (`Home`, `Overview`, `Why`, `Analysis`) covering 1,744,885 offered calls across Feb–Apr 2022.
- **Python Verification Pipeline (`analysis/verify_kpis.py`):** Zero-dependency CLI validating all 267 records (0 integrity errors), auditing Simple Mean ASA (`9.22`) vs. Volume-Weighted ASA (`14.30`), and exporting standardized clean CSV + JSON summaries.
- **Automated Testing (`tests/test_analytics.py`):** Full `unittest` suite verifying data integrity, KPI parity with Power BI screenshots, March 1–6 crisis concentration (59.3% of 3-month abandonment), What-If simulation bounds, and README link integrity.
- **Visuals & Documentation:** 4 vector SVG charts generated directly from verified CSV totals, plus complete technical documentation (`docs/`) and engineering audit reports (`reports/`).

---

## 4. Pre-Push Publishing Checklist

- [ ] Review `Salla_Call_Center_Performance_Presentation.pptx` Slide 12 (contains a personal phone/WhatsApp number and an older LinkedIn URL; consider removing the phone number and updating the LinkedIn URL to `https://www.linkedin.com/in/ahmedmohamedrefaat1/` before making the repo public — see `reports/SECURITY_REVIEW.md`).
- [ ] Verify `python -m unittest discover -s tests -v` passes with 0 failures.
- [ ] Add `LICENSE` (MIT) to repository root.
- [ ] Set repository description, topics, and social preview image (recommended: `screenshots/overview.png` or `screenshots/home.png`).
