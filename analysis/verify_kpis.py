#!/usr/bin/env python3
"""Salla Call Center Performance — KPI Verification & Data Cleaning Pipeline.

Reproduces and audits all KPIs from the raw February–April 2022 CSV files using
only the Python standard library (zero external dependencies).

Capabilities:
    1. Schema and mathematical integrity validation across all raw CSV records.
    2. Computation of overall, monthly, project-level, agent-level, and peak
       crisis-window (March 1–6, 2022) KPIs.
    3. Side-by-side comparison of Simple Mean ASA (Power BI overview card) vs.
       Call-Volume-Weighted ASA (SUM(Answer Time) / SUM(Calls Handled)).
    4. Programmatic What-If scenario simulation matching Power BI parameters.
    5. Standardized cleaned dataset export to data/processed/ and JSON summary
       export to reports/kpi_summary.json.

Usage:
    python analysis/verify_kpis.py
    python analysis/verify_kpis.py --export-clean --export-json
    python analysis/verify_kpis.py --json
"""

from __future__ import annotations

import argparse
import csv
import glob
import json
import os
import statistics
import sys
import time
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_RAW_DIR = PROJECT_ROOT / "data" / "raw"
DEFAULT_PROCESSED_CSV = PROJECT_ROOT / "data" / "processed" / "salla_call_center_clean.csv"
DEFAULT_JSON_OUT = PROJECT_ROOT / "reports" / "kpi_summary.json"

EXPECTED_RAW_COLUMNS = [
    "Project",
    "Date",
    "Month",
    "Forecasted Calls",
    "Calls Offered",
    "Calls Handled",
    "Calls Handled With in Thrshold",
    "Calls Abandon",
    "ASA",
    "Answer Time",
    "Agent Name",
]


@dataclass(frozen=True)
class CallRecord:
    """Normalized representation of one daily Project-level call center row."""

    project: str
    date: datetime
    raw_month_label: str
    forecasted_calls: int
    calls_offered: int
    calls_handled: int
    calls_within_threshold: int
    calls_abandoned: int
    asa: float
    answer_time: float
    agent_name: str
    source_file: str

    @property
    def month_key(self) -> str:
        return self.date.strftime("%Y-%m")

    @property
    def month_name(self) -> str:
        return self.date.strftime("%B")

    @property
    def day_of_week(self) -> str:
        return self.date.strftime("%A")

    @property
    def handling_ratio(self) -> float:
        return self.calls_handled / self.calls_offered if self.calls_offered else 0.0

    @property
    def service_level(self) -> float:
        return self.calls_within_threshold / self.calls_offered if self.calls_offered else 0.0

    @property
    def abandonment_rate(self) -> float:
        return self.calls_abandoned / self.calls_offered if self.calls_offered else 0.0

    @property
    def efficiency(self) -> float:
        """Matches Power BI Efficiency measure: Handling Ratio * Service Level."""
        return self.handling_ratio * self.service_level


def load_raw_records(raw_dir: Path = DEFAULT_RAW_DIR) -> tuple[list[CallRecord], list[str]]:
    """Load and parse all raw CSV files from raw_dir."""
    csv_paths = sorted(glob.glob(str(raw_dir / "*.csv")))
    if not csv_paths:
        raise FileNotFoundError(f"No CSV files found in {raw_dir}")

    records: list[CallRecord] = []
    files_loaded: list[str] = []

    for path_str in csv_paths:
        path = Path(path_str)
        files_loaded.append(path.name)
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames != EXPECTED_RAW_COLUMNS:
                raise ValueError(
                    f"Schema mismatch in {path.name}: expected {EXPECTED_RAW_COLUMNS}, "
                    f"got {reader.fieldnames}"
                )
            for row_idx, row in enumerate(reader, start=2):
                try:
                    record = CallRecord(
                        project=row["Project"].strip(),
                        date=datetime.strptime(row["Date"].strip(), "%m/%d/%Y"),
                        raw_month_label=row["Month"].strip(),
                        forecasted_calls=int(row["Forecasted Calls"].strip()),
                        calls_offered=int(row["Calls Offered"].strip()),
                        calls_handled=int(row["Calls Handled"].strip()),
                        calls_within_threshold=int(row["Calls Handled With in Thrshold"].strip()),
                        calls_abandoned=int(row["Calls Abandon"].strip()),
                        asa=float(row["ASA"].strip()),
                        answer_time=float(row["Answer Time"].strip()),
                        agent_name=row["Agent Name"].strip(),
                        source_file=path.name,
                    )
                except (KeyError, ValueError) as exc:
                    raise ValueError(
                        f"Failed parsing {path.name} line {row_idx}: {exc}"
                    ) from exc
                records.append(record)

    records.sort(key=lambda r: (r.date, r.project))
    return records, files_loaded


def validate_records(records: list[CallRecord]) -> dict[str, Any]:
    """Run mathematical, relational, and data-quality validation checks."""
    issues: list[str] = []
    seen_keys: set[tuple[str, datetime]] = set()
    duplicate_keys = 0
    balance_mismatches = 0
    threshold_mismatches = 0
    asa_mismatches = 0
    negative_values = 0
    inconsistent_month_labels: set[str] = set()

    for rec in records:
        key = (rec.project, rec.date)
        if key in seen_keys:
            duplicate_keys += 1
            issues.append(f"Duplicate key: {rec.project} on {rec.date.date()}")
        seen_keys.add(key)

        if min(
            rec.forecasted_calls,
            rec.calls_offered,
            rec.calls_handled,
            rec.calls_within_threshold,
            rec.calls_abandoned,
            rec.asa,
            rec.answer_time,
        ) < 0:
            negative_values += 1
            issues.append(f"Negative value in {rec.project} on {rec.date.date()}")

        if rec.calls_offered != rec.calls_handled + rec.calls_abandoned:
            balance_mismatches += 1
            issues.append(
                f"Balance mismatch {rec.project} {rec.date.date()}: "
                f"{rec.calls_offered} != {rec.calls_handled} + {rec.calls_abandoned}"
            )

        if rec.calls_within_threshold > rec.calls_handled:
            threshold_mismatches += 1
            issues.append(
                f"Threshold > Handled {rec.project} {rec.date.date()}: "
                f"{rec.calls_within_threshold} > {rec.calls_handled}"
            )

        expected_asa = rec.answer_time / rec.calls_handled if rec.calls_handled else 0.0
        if abs(expected_asa - rec.asa) > 1e-4:
            asa_mismatches += 1
            issues.append(
                f"ASA mismatch {rec.project} {rec.date.date()}: "
                f"{rec.asa} vs {expected_asa}"
            )

        # Track non-standard Month label format (e.g., '22-Feb' vs 'Mar-22')
        if rec.raw_month_label != rec.date.strftime("%b-%y"):
            inconsistent_month_labels.add(rec.raw_month_label)

    unique_dates = sorted({r.date for r in records})
    unique_projects = sorted({r.project for r in records})
    unique_agents = sorted({r.agent_name for r in records})

    return {
        "passed": len(issues) == 0,
        "total_records": len(records),
        "unique_dates": len(unique_dates),
        "date_min": unique_dates[0].strftime("%Y-%m-%d") if unique_dates else None,
        "date_max": unique_dates[-1].strftime("%Y-%m-%d") if unique_dates else None,
        "unique_projects": unique_projects,
        "unique_agents_count": len(unique_agents),
        "duplicate_keys": duplicate_keys,
        "negative_values": negative_values,
        "balance_mismatches": balance_mismatches,
        "threshold_mismatches": threshold_mismatches,
        "asa_mismatches": asa_mismatches,
        "non_standard_month_labels": sorted(inconsistent_month_labels),
        "issues": issues,
    }


def aggregate_kpis(records: list[CallRecord]) -> dict[str, Any]:
    """Compute canonical call center KPIs for any slice of records."""
    if not records:
        return {}

    forecasted = sum(r.forecasted_calls for r in records)
    offered = sum(r.calls_offered for r in records)
    handled = sum(r.calls_handled for r in records)
    within_threshold = sum(r.calls_within_threshold for r in records)
    abandoned = sum(r.calls_abandoned for r in records)
    answer_time = sum(r.answer_time for r in records)

    handling_ratio = handled / offered if offered else 0.0
    service_level = within_threshold / offered if offered else 0.0
    threshold_of_handled = within_threshold / handled if handled else 0.0
    abandonment_rate = abandoned / offered if offered else 0.0
    efficiency = handling_ratio * service_level
    simple_mean_asa = statistics.mean(r.asa for r in records)
    weighted_asa = answer_time / handled if handled else 0.0
    forecast_variance = offered - forecasted
    forecast_variance_pct = (forecast_variance / forecasted) if forecasted else 0.0

    return {
        "records": len(records),
        "forecasted_calls": forecasted,
        "calls_offered": offered,
        "calls_handled": handled,
        "calls_within_threshold": within_threshold,
        "calls_abandoned": abandoned,
        "total_answer_time": round(answer_time, 2),
        "handling_ratio_pct": round(handling_ratio * 100, 2),
        "service_level_pct": round(service_level * 100, 2),
        "sla_of_handled_pct": round(threshold_of_handled * 100, 2),
        "abandonment_rate_pct": round(abandonment_rate * 100, 2),
        "efficiency_pct": round(efficiency * 100, 2),
        "simple_mean_asa": round(simple_mean_asa, 2),
        "weighted_asa": round(weighted_asa, 2),
        "asa_gap_pct": round(((weighted_asa - simple_mean_asa) / simple_mean_asa) * 100, 2)
        if simple_mean_asa
        else 0.0,
        "forecast_variance": forecast_variance,
        "forecast_variance_pct": round(forecast_variance_pct * 100, 2),
    }


def simulate_what_if(
    baseline: dict[str, Any],
    handled_delta: int = 0,
    abandoned_delta: int = 0,
) -> dict[str, Any]:
    """Simulate hypothetical Calls Handled / Calls Abandoned adjustments.

    Mirrors the Power BI What-If parameter concept while enforcing non-negative
    bounds so scenario outputs remain mathematically valid.
    """
    sim_handled = max(0, baseline["calls_handled"] + handled_delta)
    sim_abandoned = max(0, baseline["calls_abandoned"] + abandoned_delta)
    sim_offered = sim_handled + sim_abandoned
    if sim_offered == 0:
        return {
            "calls_offered": 0,
            "calls_handled": 0,
            "calls_abandoned": 0,
            "handling_ratio_pct": 0.0,
            "service_level_pct": 0.0,
            "abandonment_rate_pct": 0.0,
        }

    # Preserve baseline within-threshold share of handled calls unless capped
    base_thr_ratio = (
        baseline["calls_within_threshold"] / baseline["calls_handled"]
        if baseline["calls_handled"]
        else 0.0
    )
    sim_within_threshold = min(sim_handled, round(sim_handled * base_thr_ratio))

    return {
        "calls_offered": sim_offered,
        "calls_handled": sim_handled,
        "calls_abandoned": sim_abandoned,
        "handling_ratio_pct": round((sim_handled / sim_offered) * 100, 2),
        "service_level_pct": round((sim_within_threshold / sim_offered) * 100, 2),
        "abandonment_rate_pct": round((sim_abandoned / sim_offered) * 100, 2),
    }


def build_full_summary(records: list[CallRecord], files_loaded: list[str]) -> dict[str, Any]:
    """Assemble the complete verified analytical summary."""
    validation = validate_records(records)
    overall = aggregate_kpis(records)

    by_month_groups: dict[str, list[CallRecord]] = defaultdict(list)
    by_project_groups: dict[str, list[CallRecord]] = defaultdict(list)
    by_agent_groups: dict[str, list[CallRecord]] = defaultdict(list)
    march_agent_groups: dict[str, list[CallRecord]] = defaultdict(list)

    for rec in records:
        by_month_groups[rec.month_key].append(rec)
        by_project_groups[rec.project].append(rec)
        by_agent_groups[rec.agent_name].append(rec)
        if rec.month_key == "2022-03":
            march_agent_groups[rec.agent_name].append(rec)

    monthly = {}
    for m_key in sorted(by_month_groups):
        agg = aggregate_kpis(by_month_groups[m_key])
        agg["month_name"] = by_month_groups[m_key][0].month_name
        agg["share_of_offered_pct"] = round(
            (agg["calls_offered"] / overall["calls_offered"]) * 100, 2
        )
        agg["share_of_abandoned_pct"] = round(
            (agg["calls_abandoned"] / overall["calls_abandoned"]) * 100, 2
        )
        monthly[m_key] = agg

    projects = {}
    for p_key in sorted(by_project_groups):
        agg = aggregate_kpis(by_project_groups[p_key])
        agg["share_of_offered_pct"] = round(
            (agg["calls_offered"] / overall["calls_offered"]) * 100, 2
        )
        agg["share_of_abandoned_pct"] = round(
            (agg["calls_abandoned"] / overall["calls_abandoned"]) * 100, 2
        )
        projects[p_key] = agg

    crisis_records = [
        r for r in records if r.month_key == "2022-03" and 1 <= r.date.day <= 6
    ]
    crisis = aggregate_kpis(crisis_records)
    crisis["share_of_3mo_offered_pct"] = round(
        (crisis["calls_offered"] / overall["calls_offered"]) * 100, 2
    )
    crisis["share_of_3mo_abandoned_pct"] = round(
        (crisis["calls_abandoned"] / overall["calls_abandoned"]) * 100, 2
    )
    crisis["share_of_march_abandoned_pct"] = round(
        (crisis["calls_abandoned"] / monthly["2022-03"]["calls_abandoned"]) * 100, 2
    )

    agents_all = {
        agent: aggregate_kpis(grp)
        for agent, grp in sorted(
            by_agent_groups.items(),
            key=lambda kv: sum(x.calls_abandoned for x in kv[1]),
            reverse=True,
        )
    }
    agents_march = {
        agent: aggregate_kpis(grp)
        for agent, grp in sorted(
            march_agent_groups.items(),
            key=lambda kv: sum(x.calls_abandoned for x in kv[1]),
            reverse=True,
        )
    }

    top_abandonment_days = [
        {
            "date": r.date.strftime("%Y-%m-%d"),
            "project": r.project,
            "agent_name": r.agent_name,
            "calls_offered": r.calls_offered,
            "calls_abandoned": r.calls_abandoned,
            "abandonment_rate_pct": round(r.abandonment_rate * 100, 2),
            "asa": round(r.asa, 2),
        }
        for r in sorted(records, key=lambda x: x.calls_abandoned, reverse=True)[:10]
    ]

    return {
        "files_loaded": files_loaded,
        "validation": validation,
        "overall": overall,
        "monthly": monthly,
        "projects": projects,
        "march_1_to_6_crisis": crisis,
        "agents_all_months": agents_all,
        "agents_march_only": agents_march,
        "top_10_abandonment_days": top_abandonment_days,
    }


def export_clean_csv(records: list[CallRecord], output_path: Path = DEFAULT_PROCESSED_CSV) -> Path:
    """Export standardized, typo-free, ISO-dated dataset to data/processed/."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "Project",
        "Date",
        "Month",
        "Month_Name",
        "Day_of_Week",
        "Forecasted_Calls",
        "Calls_Offered",
        "Calls_Handled",
        "Calls_Handled_Within_Threshold",
        "Calls_Abandoned",
        "ASA",
        "Answer_Time",
        "Agent_Name",
        "Handling_Ratio",
        "Service_Level",
        "Abandonment_Rate",
        "Efficiency",
        "Source_File",
    ]
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for r in records:
            writer.writerow(
                {
                    "Project": r.project,
                    "Date": r.date.strftime("%Y-%m-%d"),
                    "Month": r.month_key,
                    "Month_Name": r.month_name,
                    "Day_of_Week": r.day_of_week,
                    "Forecasted_Calls": r.forecasted_calls,
                    "Calls_Offered": r.calls_offered,
                    "Calls_Handled": r.calls_handled,
                    "Calls_Handled_Within_Threshold": r.calls_within_threshold,
                    "Calls_Abandoned": r.calls_abandoned,
                    "ASA": f"{r.asa:.6f}",
                    "Answer_Time": f"{r.answer_time:.0f}",
                    "Agent_Name": r.agent_name,
                    "Handling_Ratio": f"{r.handling_ratio:.6f}",
                    "Service_Level": f"{r.service_level:.6f}",
                    "Abandonment_Rate": f"{r.abandonment_rate:.6f}",
                    "Efficiency": f"{r.efficiency:.6f}",
                    "Source_File": r.source_file,
                }
            )
    return output_path


def print_human_report(summary: dict[str, Any], elapsed_ms: float) -> None:
    """Print a clean, recruiter-readable CLI verification report."""
    val = summary["validation"]
    ov = summary["overall"]
    cr = summary["march_1_to_6_crisis"]

    print("=" * 72)
    print("SALLA CALL CENTER PERFORMANCE — VERIFIED KPI & DATA INTEGRITY REPORT")
    print("=" * 72)
    print(f"Files loaded       : {len(summary['files_loaded'])} ({', '.join(summary['files_loaded'])})")
    print(f"Records validated  : {val['total_records']} ({val['date_min']} to {val['date_max']})")
    print(f"Integrity status   : {'PASS (0 errors)' if val['passed'] else 'FAIL'}")
    if val["non_standard_month_labels"]:
        print(f"Raw format notice  : Non-standard Month labels detected: {val['non_standard_month_labels']}")

    print("\n--- OVERALL KPIs (FEB–APR 2022) ---")
    print(f"Forecasted Calls   : {ov['forecasted_calls']:>12,}")
    print(f"Calls Offered      : {ov['calls_offered']:>12,}")
    print(f"Calls Handled      : {ov['calls_handled']:>12,}  (Handling Ratio: {ov['handling_ratio_pct']:.2f}%)")
    print(f"Within Threshold   : {ov['calls_within_threshold']:>12,}  (Service Level : {ov['service_level_pct']:.2f}%)")
    print(f"Calls Abandoned    : {ov['calls_abandoned']:>12,}  (Abandon Rate  : {ov['abandonment_rate_pct']:.2f}%)")
    print(f"Efficiency (HR*SL) : {ov['efficiency_pct']:>11.2f}%")
    print(f"Simple Mean ASA    : {ov['simple_mean_asa']:>12.2f}  (Power BI Overview card)")
    print(f"Weighted ASA       : {ov['weighted_asa']:>12.2f}  (+{ov['asa_gap_pct']:.1f}% vs. unweighted mean)")

    print("\n--- MONTHLY BREAKDOWN ---")
    print(f"{'Month':<12} {'Offered':>10} {'Handled':>10} {'Aband':>8} {'SL%':>7} {'Abn%':>7} {'sASA':>7} {'wASA':>7}")
    for m_key, m in summary["monthly"].items():
        print(
            f"{m['month_name']:<12} {m['calls_offered']:>10,} {m['calls_handled']:>10,} "
            f"{m['calls_abandoned']:>8,} {m['service_level_pct']:>6.2f}% "
            f"{m['abandonment_rate_pct']:>6.2f}% {m['simple_mean_asa']:>7.2f} {m['weighted_asa']:>7.2f}"
        )

    print("\n--- PROJECT BREAKDOWN ---")
    print(f"{'Project':<12} {'Offered':>10} {'Share':>7} {'Aband':>8} {'SL%':>7} {'Eff%':>7} {'Abn%':>7} {'wASA':>7}")
    for p_key, p in summary["projects"].items():
        print(
            f"{p_key:<12} {p['calls_offered']:>10,} {p['share_of_offered_pct']:>6.1f}% "
            f"{p['calls_abandoned']:>8,} {p['service_level_pct']:>6.2f}% "
            f"{p['efficiency_pct']:>6.2f}% {p['abandonment_rate_pct']:>6.2f}% {p['weighted_asa']:>7.2f}"
        )

    print("\n--- MARCH 1–6 CRISIS WINDOW (6 DAYS / 18 RECORDS) ---")
    print(
        f"Offered: {cr['calls_offered']:,} ({cr['share_of_3mo_offered_pct']:.1f}% of 3-mo) | "
        f"Abandoned: {cr['calls_abandoned']:,} ({cr['share_of_3mo_abandoned_pct']:.1f}% of 3-mo, "
        f"{cr['share_of_march_abandoned_pct']:.1f}% of March)"
    )
    print(
        f"Service Level: {cr['service_level_pct']:.2f}% | "
        f"Abandonment Rate: {cr['abandonment_rate_pct']:.2f}% | "
        f"Weighted ASA: {cr['weighted_asa']:.2f}"
    )
    print(f"\nCompleted in {elapsed_ms:.2f} ms.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Verify Salla Call Center KPIs and optionally export cleaned outputs."
    )
    parser.add_argument("--raw-dir", type=Path, default=DEFAULT_RAW_DIR, help="Path to raw CSV folder.")
    parser.add_argument("--json", action="store_true", help="Print full summary as JSON to stdout.")
    parser.add_argument("--export-clean", action="store_true", help="Write standardized CSV to data/processed/.")
    parser.add_argument("--export-json", action="store_true", help="Write summary JSON to reports/kpi_summary.json.")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero if any validation issue is detected.")
    args = parser.parse_args(argv)

    t0 = time.perf_counter()
    records, files_loaded = load_raw_records(args.raw_dir)
    summary = build_full_summary(records, files_loaded)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    if args.export_clean:
        out_csv = export_clean_csv(records)
        if not args.json:
            print(f"[EXPORT] Clean dataset written to: {out_csv.relative_to(PROJECT_ROOT)}")

    if args.export_json:
        DEFAULT_JSON_OUT.parent.mkdir(parents=True, exist_ok=True)
        DEFAULT_JSON_OUT.write_text(json.dumps(summary, indent=2), encoding="utf-8")
        if not args.json:
            print(f"[EXPORT] KPI summary written to  : {DEFAULT_JSON_OUT.relative_to(PROJECT_ROOT)}")

    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        print_human_report(summary, elapsed_ms)

    if args.strict and not summary["validation"]["passed"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
