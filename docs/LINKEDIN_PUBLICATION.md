# LinkedIn Publication Package

Prepared for **Ahmed Mohamed Refaat** (`https://www.linkedin.com/in/ahmedmohamedrefaat1/`).

> **Safety Note:** Nothing has been posted to LinkedIn automatically. All copy below is ready to paste directly into your LinkedIn profile and feed.

---

## 1. LinkedIn Featured Project Entry

### Project Title
`Salla Call Center Performance Analytics — Power BI Dashboard & Automated KPI Verification`

### Project Link
`https://github.com/ahmedmohamedrefaat1/salla-call-center-performance-powerbi`

### Project Description (Copy-Paste Ready)
Built an end-to-end Business Intelligence and operational analytics solution analyzing 1,744,885 inbound call center interactions across February–April 2022 (Projects A, B, and C) using Power BI, Power Query, DAX, and Python.

While aggregate three-month metrics looked healthy (98.68% handling ratio, 91.06% service level, 1.32% abandonment rate), granular drill-down revealed that 81.6% of all abandoned calls occurred in March—and 59.3% (13,659 of 23,043) were concentrated in a single 6-day crisis window (March 1–6), where service level dropped to 56.87%. Project B accounted for 51.6% of volume but 64.8% of total abandonment.

Key deliverables:
• Interactive 4-page Power BI report (Home, Executive Overview, Agent Diagnostics, and What-If Scenario Simulator).
• Zero-dependency Python verification pipeline (verify_kpis.py) validating 100% mathematical integrity across all 267 source records and auditing unweighted ASA (9.22) vs. call-volume-weighted ASA (14.30).
• Automated unittest suite verifying KPI parity, What-If boundary behavior, cleaned dataset export, and documentation link integrity.
• Executive presentation and full technical documentation (KPI definitions, data dictionary, architecture, and audit reports).

### Skills to Tag on LinkedIn
- Microsoft Power BI
- DAX (Data Analysis Expressions)
- Power Query
- Business Intelligence (BI)
- Data Analytics
- KPI Reporting & Dashboards
- Data Visualization
- Python
- Data Validation & Quality Assurance
- Operational Analytics

### Recommended Media Upload Order
1. `screenshots/overview.png` — Executive KPI Overview (strongest first visual)
2. `assets/daily_crisis_timeline.svg` (or exported PNG) — March 1–6 Crisis Window visual
3. `assets/monthly_performance_trends.svg` — Forecast vs. Offered & Weighted vs. Simple ASA
4. `screenshots/agent-performance.png` — Agent Diagnostics view
5. `screenshots/home.png` — Branded landing page

---

## 2. LinkedIn Announcement Post (Copy-Paste Ready)

A 98.68% call handling ratio sounds like a smooth operation—until you look beneath the average.

I recently completed and audited an end-to-end Call Center Performance Analytics project (Salla Call Center, Feb–Apr 2022) covering 1.74 million offered calls across three operational queues (Projects A, B, and C), built with Power BI, Power Query, DAX, and a companion Python verification suite.

Here is what stood out when moving from headline KPIs to daily and project-level analysis:

1️⃣ **Six days drove nearly 60% of quarterly abandonment.**
March accounted for 81.6% of all abandoned calls (18,802 of 23,043), and just six days—March 1 to March 6—generated 59.3% of all three-month abandonment, pushing Service Level down to 56.87%. Yet later in the same month (March 24), the center absorbed its single highest volume day (30,381 calls on Project B) at only 2.47% abandonment. That points to a localized operational disruption rather than a simple volume ceiling.

2️⃣ **Project B is the primary capacity bottleneck.**
Project B carried 51.6% of call volume but accounted for 64.8% of all abandoned calls (14,942)—making targeted overflow routing and peak-interval staffing there the highest-leverage intervention.

3️⃣ **Unweighted averages can hide caller wait times.**
Because low-volume Project C (4.5% of calls) represents one-third of all daily rows, a simple average of row-level ASA reports 9.22—whereas true call-volume-weighted ASA (`SUM(Answer Time) / SUM(Calls Handled)`) is 14.30 (+55%). Documenting and auditing that distinction was one of the most valuable lessons of this build.

4️⃣ **Raw agent totals need workload context.**
In daily project-level data, a single crisis day can account for over 60% of an agent's three-month abandoned call total—a strong reminder not to rank people without normalizing for queue and shift exposure.

To make the project reproducible and verifiable beyond the `.pbix` file, I also added a zero-dependency Python verification pipeline, standardized clean dataset export, SVG analytical charts, and an automated `unittest` suite checking mathematical integrity across all 267 records.

Explore the full repository, Power BI file, documentation, and verification scripts here:
🔗 https://github.com/ahmedmohamedrefaat1/salla-call-center-performance-powerbi

I would welcome feedback from fellow BI developers and data analysts—especially on how you handle weighted vs. unweighted SLA/ASA metrics in executive dashboards.

#PowerBI #BusinessIntelligence #DataAnalytics #DAX #DataVisualization #CallCenterAnalytics #Python #PortfolioProject
