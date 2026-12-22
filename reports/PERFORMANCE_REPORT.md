# Performance Report

This report documents actual measured benchmarks for the Python verification & chart-generation pipeline and a technical performance review of the Power BI semantic model (`dashboard/Salla.pbix`).

---

## 1. Python Pipeline Benchmarks (Measured)

Measured on Windows (Python 3.12.10, standard library only) using `time.perf_counter()` and `tracemalloc`:

| Workload | Execution Time | Peak Traced Memory | Output |
|:--|--:|--:|:--|
| `verify_kpis.py` (CLI end-to-end: load 3 CSVs, validate 267 rows, compute all KPIs, export clean CSV + JSON) | **45.82 ms** | — | `salla_call_center_clean.csv` + `kpi_summary.json` |
| `verify_kpis.load_raw_records()` + `build_full_summary()` (instrumented with `tracemalloc`) | **145.16 ms** | **563.9 KB** | Full in-memory validation & aggregation |
| `generate_charts.main()` (generate 4 vector SVGs, instrumented with `tracemalloc`) | **175.26 ms** | **300.9 KB** | 4 SVG files totaling 26.5 KB |
| `python -m unittest discover -s tests -v` (9 automated tests) | **~70 ms** | — | Full regression verification |

**Key Efficiency Choice:** Using Python's standard library (`csv`, `statistics`, `datetime`, `unittest`) eliminates heavy third-party import overhead (`pandas`/`matplotlib` typically add 800–1,500 ms cold-start latency and ~60+ MB RAM) while keeping setup instantaneous (`0` external dependencies to install).

---

## 2. Power BI Model & Visual Performance Analysis (`dashboard/Salla.pbix`)

Based on direct inspection of `dashboard/Salla.pbix` (`DataModel`: 169 KB, `Report/Layout`: 361 KB, embedded images: ~2.4 MB):

| Area | Current State | Assessment & Optimization Guidance |
|:--|:--|:--|
| **Data Model Size** | 169 KB (267 rows, 5 tables) | Negligible memory footprint; VertiPaq compression handles this instantaneously. |
| **Static Image Assets** | `___6423442688852136.png` (1.54 MB) and `salla_chat...png` (854 KB) account for **90%** of total `.pbix` file size (2.66 MB) | Compressing landing-page background PNGs to WebP/optimized JPEG (<300 KB) would cut `.pbix` size and Power BI Service load time by ~70%. |
| **Auto Date/Time Hierarchy** | Visuals reference `Sallah Project.Date.Variation.Date Hierarchy.Month` | Acceptable at 267 rows, but for larger datasets disable **Auto Date/Time** and use a dedicated `Dim_Date` table to avoid hidden calendar table bloat. |
| **Visual Density** | Overview page contains 21 visual containers (including navigation buttons, shapes, and 3 slicers) | Within Power BI's recommended ceiling (<25 visuals per page), though grouping static shapes into a single background SVG/image would reduce render calls. |
