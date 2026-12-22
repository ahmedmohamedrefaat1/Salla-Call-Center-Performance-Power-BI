# Business Insights & Operational Findings

All findings below are strictly derived from the verified 267-record dataset (`data/raw/`, February–April 2022) and reproduced by `analysis/verify_kpis.py`. Correlations and concentrations are distinguished carefully from unproven root causes.

---

## Executive Summary

Across February–April 2022, Salla Call Center received **1,744,885 offered calls** and handled **1,721,842** (**98.68% handling ratio**, **91.06% service level**, **1.32% abandonment rate**). While these three-month aggregate metrics appear healthy, granular analysis reveals **severe, highly localized operational strain**:

1. **81.6% of all abandoned calls occurred in March** (18,802 of 23,043).
2. **59.3% of all 3-month abandoned calls occurred in just 6 days (March 1–6)** — a 6-day crisis window where Service Level collapsed to **56.87%** and Volume-Weighted ASA spiked to **73.42**.
3. **Project B absorbed 51.6% of total volume but suffered 64.8% of all abandonment** (14,942 calls, 1.66% abandonment rate).
4. **Forecasted volume exceeded actual offered volume by 692,186 calls (+39.7% over-forecast)** across the quarter, indicating static forecasting that failed to anticipate the sharp March 1–6 surge.

---

## Finding 1 — The 6-Day Crisis Window (March 1–6, 2022)

| Period | Days | Offered Calls | Abandoned Calls | Share of 3-Mo Abandonment | Service Level | Abandonment Rate | Weighted ASA |
|:--|--:|--:|--:|--:|--:|--:|--:|
| **February 2022** | 28 | 446,217 | 2,122 | 9.2% | 94.68% | 0.48% | 7.83 |
| **March 1–6 (Crisis)** | **6** | **210,273** | **13,659** | **59.3%** | **56.87%** | **6.50%** | **73.42** |
| **March 7–31 (Post-Crisis)** | 25 | 665,926 | 5,143 | 22.3% | 96.59% | 0.77% | 5.20 |
| **April 2022** | 30 | 422,469 | 2,119 | 9.2% | 95.53% | 0.50% | 7.98 |
| **Total (Feb–Apr)** | **89** | **1,744,885** | **23,043** | **100.0%** | **91.06%** | **1.32%** | **14.30** |

**Peak Single-Day Stress:**
- **March 5, 2022 (Project B):** 17,965 offered calls, **3,101 abandoned** (17.26% abandonment rate), ASA **180.90**.
- **March 6, 2022 (Project B):** 21,739 offered calls, **1,934 abandoned** (8.90%), ASA **89.54**.
- **March 24, 2022 (Project B):** Highest single-day call volume in the dataset (**30,381 offered calls**), yet abandonment was contained to **751 calls (2.47%)** and ASA to **25.41** — demonstrating that the center could absorb massive volume much more effectively later in March than during March 1–6.

**Business Implication:** Do not treat March as a uniform capacity failure. Investigate what specifically occurred during **March 1–6** (e.g., promotional events, system/outage incidents, understaffed shifts, or routing misconfigurations) and compare against how the larger March 24 spike was successfully managed.

---

## Finding 2 — Project B Is the Primary Operational Bottleneck

| Project | Offered Calls | Share of Volume | Abandoned Calls | Share of Abandonment | Service Level | Efficiency | Abandonment Rate | Weighted ASA |
|:--|--:|--:|--:|--:|--:|--:|--:|--:|
| **Project A** | 767,109 | 44.0% | 7,433 | 32.3% | 91.50% | 90.61% | 0.97% | 13.35 |
| **Project B** | **899,756** | **51.6%** | **14,942** | **64.8%** | **90.33%** | **88.83%** | **1.66%** | **15.86** |
| **Project C** | 78,020 | 4.5% | 668 | 2.9% | 95.16% | 94.35% | 0.86% | 5.91 |

**Business Implication:** Project B accounts for nearly **two-thirds of all abandoned calls** and exhibits an abandonment rate **1.7× higher than Project A** and **1.9× higher than Project C**. Prioritizing queue overflow rules, cross-skilling, and peak-interval staffing on Project B yields the highest operational return.

---

## Finding 3 — Unweighted ASA Understates True Caller Wait Experience by 55%

- Power BI's Overview KPI card reports **Simple Mean ASA = 9.22** (unweighted mean of 267 daily project rows).
- True **Call-Volume-Weighted ASA = 14.30** (`24,628,080 / 1,721,842`).
- In March, Simple Mean ASA is `14.43`, while Weighted ASA reaches `20.75`.

**Business Implication:** Relying on unweighted row averages masks caller wait-time pain in high-volume queues (Projects A and B) because low-volume Project C (4.5% of calls) accounts for 33.3% of rows.

---

## Finding 4 — Agent Metrics Require Workload & Crisis-Day Context

In the dataset, each row is a `Project × Date` aggregate carrying a single `Agent Name`. Consequently, agents assigned to crisis days exhibit dramatically skewed raw totals:
- **Huda** shows 4,582 abandoned calls across 3 months — **67.7% (3,101)** came from a single crisis row (`2022-03-05`, Project B).
- **Dina** shows 4,565 abandoned calls — **42.4% (1,934)** came from `2022-03-06` (Project B) and **16.5% (751)** from the March 24 volume surge.

**Business Implication:** Raw agent ASA and abandonment totals **must not be used for individual performance ranking or disciplinary action**. Normalize by queue, shift, call complexity, and interval volume before coaching.

---

## Prioritized Operational Recommendations

1. **Audit March 1–6 Root Causes:** Review WFM shift schedules, IVR/routing logs, and marketing/platform events for March 1–6 versus March 24.
2. **Implement Overflow Routing for Project B:** Configure dynamic skill-based overflow between Project B and Project A/C during queue wait spikes.
3. **Recalibrate Forecasting Models:** Address the persistent over-forecasting (-28.4% actual vs. forecast overall) while adding volatility buffers for promotional or seasonal spikes.
4. **Upgrade Executive Reporting to Volume-Weighted ASA:** Replace `AVERAGE(ASA)` with `DIVIDE(SUM(Answer Time), SUM(Calls Handled))` in production Power BI reporting.
