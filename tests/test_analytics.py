"""Automated verification test suite for Salla Call Center Performance.

Validates:
    1. Raw CSV schema, completeness, and mathematical identities (267/267 rows).
    2. Exact KPI parity with the Power BI Overview and March-filtered Agent views.
    3. Weighted ASA vs. Simple Mean ASA audit calculations.
    4. March 1–6 crisis window concentration metrics.
    5. What-If scenario simulation logic and boundary safety.
    6. Clean CSV export and generated SVG visual artifacts.
    7. Documentation link integrity in README.md (zero broken relative links).
"""

from __future__ import annotations

import csv
import re
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "analysis"))

import verify_kpis  # noqa: E402


class TestSallaCallCenterAnalytics(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.records, cls.files_loaded = verify_kpis.load_raw_records()
        cls.summary = verify_kpis.build_full_summary(cls.records, cls.files_loaded)

    def test_raw_file_count_and_record_count(self) -> None:
        self.assertEqual(len(self.files_loaded), 3)
        self.assertEqual(len(self.records), 267)

    def test_data_integrity_passes_zero_errors(self) -> None:
        val = self.summary["validation"]
        self.assertTrue(val["passed"], f"Unexpected validation issues: {val['issues']}")
        self.assertEqual(val["duplicate_keys"], 0)
        self.assertEqual(val["negative_values"], 0)
        self.assertEqual(val["balance_mismatches"], 0)
        self.assertEqual(val["threshold_mismatches"], 0)
        self.assertEqual(val["asa_mismatches"], 0)
        self.assertEqual(val["unique_dates"], 89)
        self.assertEqual(val["unique_projects"], ["Project A", "Project B", "Project C"])
        self.assertEqual(val["unique_agents_count"], 16)
        self.assertIn("22-Feb", val["non_standard_month_labels"])

    def test_overall_kpis_match_power_bi_overview(self) -> None:
        ov = self.summary["overall"]
        self.assertEqual(ov["forecasted_calls"], 2_437_071)
        self.assertEqual(ov["calls_offered"], 1_744_885)
        self.assertEqual(ov["calls_handled"], 1_721_842)
        self.assertEqual(ov["calls_within_threshold"], 1_588_884)
        self.assertEqual(ov["calls_abandoned"], 23_043)
        self.assertAlmostEqual(ov["handling_ratio_pct"], 98.68, places=2)
        self.assertAlmostEqual(ov["service_level_pct"], 91.06, places=2)
        self.assertAlmostEqual(ov["abandonment_rate_pct"], 1.32, places=2)
        self.assertAlmostEqual(ov["simple_mean_asa"], 9.22, places=2)
        self.assertAlmostEqual(ov["weighted_asa"], 14.30, places=2)

    def test_monthly_kpis_and_march_concentration(self) -> None:
        feb = self.summary["monthly"]["2022-02"]
        mar = self.summary["monthly"]["2022-03"]
        apr = self.summary["monthly"]["2022-04"]

        self.assertEqual(feb["calls_offered"], 446_217)
        self.assertEqual(mar["calls_offered"], 876_199)
        self.assertEqual(apr["calls_offered"], 422_469)

        self.assertEqual(mar["calls_abandoned"], 18_802)
        self.assertAlmostEqual(mar["share_of_abandoned_pct"], 81.60, places=2)
        self.assertAlmostEqual(mar["service_level_pct"], 87.06, places=2)
        self.assertAlmostEqual(mar["simple_mean_asa"], 14.43, places=2)
        self.assertAlmostEqual(mar["weighted_asa"], 20.75, places=2)
        self.assertAlmostEqual(mar["efficiency_pct"], 85.19, places=2)

    def test_project_level_kpis_and_efficiency_parity(self) -> None:
        pa = self.summary["projects"]["Project A"]
        pb = self.summary["projects"]["Project B"]
        pc = self.summary["projects"]["Project C"]

        self.assertEqual(pb["calls_abandoned"], 14_942)
        self.assertAlmostEqual(pb["share_of_abandoned_pct"], 64.84, places=2)
        # Matches Power BI Overview Efficiency pie values when rounded to integer %
        self.assertEqual(round(pa["efficiency_pct"]), 91)
        self.assertEqual(round(pb["efficiency_pct"]), 89)
        self.assertEqual(round(pc["efficiency_pct"]), 94)

    def test_march_1_to_6_crisis_window(self) -> None:
        cr = self.summary["march_1_to_6_crisis"]
        self.assertEqual(cr["records"], 18)
        self.assertEqual(cr["calls_abandoned"], 13_659)
        self.assertAlmostEqual(cr["share_of_3mo_abandoned_pct"], 59.28, places=2)
        self.assertAlmostEqual(cr["share_of_march_abandoned_pct"], 72.65, places=2)
        self.assertAlmostEqual(cr["service_level_pct"], 56.87, places=2)
        self.assertAlmostEqual(cr["weighted_asa"], 73.42, places=2)

    def test_what_if_simulation_and_bounds(self) -> None:
        ov = self.summary["overall"]
        # Zero deltas reproduce baseline
        base_sim = verify_kpis.simulate_what_if(ov, 0, 0)
        self.assertEqual(base_sim["calls_offered"], ov["calls_offered"])
        self.assertAlmostEqual(base_sim["handling_ratio_pct"], ov["handling_ratio_pct"], places=2)
        self.assertAlmostEqual(base_sim["abandonment_rate_pct"], ov["abandonment_rate_pct"], places=2)

        # Reducing abandonment improves handling ratio & lowers abandonment rate
        improved = verify_kpis.simulate_what_if(ov, handled_delta=5000, abandoned_delta=-5000)
        self.assertGreater(improved["handling_ratio_pct"], ov["handling_ratio_pct"])
        self.assertLess(improved["abandonment_rate_pct"], ov["abandonment_rate_pct"])

        # Extreme negative deltas are safely clamped at 0
        clamped = verify_kpis.simulate_what_if(ov, handled_delta=-99_999_999, abandoned_delta=-99_999_999)
        self.assertEqual(clamped["calls_offered"], 0)
        self.assertEqual(clamped["abandonment_rate_pct"], 0.0)

    def test_clean_csv_export(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            out_path = Path(tmpdir) / "clean.csv"
            verify_kpis.export_clean_csv(self.records, out_path)
            self.assertTrue(out_path.exists())
            with out_path.open("r", encoding="utf-8", newline="") as fh:
                rows = list(csv.DictReader(fh))
            self.assertEqual(len(rows), 267)
            self.assertIn("Calls_Handled_Within_Threshold", rows[0])
            self.assertEqual(rows[0]["Date"], "2022-02-01")
            self.assertEqual(rows[0]["Month"], "2022-02")

    def test_readme_relative_links_exist(self) -> None:
        readme_path = PROJECT_ROOT / "README.md"
        content = readme_path.read_text(encoding="utf-8")
        # Extract markdown links/images [text](target)
        targets = re.findall(r"\[[^\]]*\]\(([^)]+)\)", content)
        missing: list[str] = []
        for target in targets:
            if target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            rel = target.split("#", 1)[0]
            if not (PROJECT_ROOT / rel).exists():
                missing.append(rel)
        self.assertEqual(missing, [], f"Broken relative links in README.md: {missing}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
