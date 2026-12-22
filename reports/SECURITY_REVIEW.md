# Security & Privacy Review

**Scope:** All source code, datasets, Power BI artifacts, presentation files, and documentation in the workspace.

---

## 1. Findings Summary

| ID | Severity | Location | Finding | Action Taken / Recommendation |
|:--|:--|:--|:--|:--|
| **SEC-01** | **Medium (PII Exposure)** | `Salla_Call_Center_Performance_Presentation.pptx` (Slide 12) | Contains a personal phone/WhatsApp number in the portfolio contact block (redacted from this report by policy) along with an older LinkedIn URL. | **Action Required Before Public Upload:** Open Slide 12 in PowerPoint, remove the personal phone/WhatsApp number (or keep only GitHub & LinkedIn), and update the LinkedIn link to `https://www.linkedin.com/in/ahmedmohamedrefaat1/`. The binary `.pptx` was not modified destructively. |
| **SEC-02** | **Low (Data Privacy)** | `data/raw/*.csv` | Contains first-name-only agent labels (`Ali`, `Dina`, `Huda`, etc.) and synthetic/anonymized project labels (`Project A`, `Project B`, `Project C`). No emails, phone numbers, national IDs, customer PII, or credentials present. | **Pass** — Safe for public portfolio publication. |
| **SEC-03** | **None (Secrets & Keys)** | Entire repository | Scanned all text files, scripts, and PBIX metadata (`Connections`, `Settings`, `Report/Layout`). Zero hardcoded API keys, passwords, tokens, or connection strings found. | **Pass** — `.gitignore` added to prevent accidental commits of `.env`, `*.key`, `*.pem`, or Power BI temp files. |
| **SEC-04** | **None (Supply Chain)** | `analysis/` & `tests/` | Python verification and chart-generation scripts use **zero third-party packages** (Python 3.10+ standard library only), eliminating third-party dependency vulnerability surface. | **Pass** — Zero CVE exposure from Python dependencies. |
| **SEC-05** | **Info (Input Validation)** | `analysis/verify_kpis.py` | Strict schema validation (`EXPECTED_RAW_COLUMNS`), numeric type parsing, HTML entity escaping in SVG output (`html.escape`), and lower-bound clamping in What-If simulation. | **Pass** — Defends against malformed CSVs and SVG injection. |

---

## 2. Security Gate Verdict

- **Code & Data Track:** **PASS** (0 secrets, 0 dependency vulnerabilities, safe input validation).
- **Pre-Publication Advisory:** Remove the personal phone number from `Salla_Call_Center_Performance_Presentation.pptx` Slide 12 before pushing to a public GitHub repository.
