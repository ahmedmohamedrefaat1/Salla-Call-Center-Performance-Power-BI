#!/usr/bin/env python3
"""Generate publication-grade SVG data visualizations and architecture diagrams
directly from the verified Salla Call Center CSV dataset.

Uses only the Python standard library (zero external dependencies) so charts
are 100% reproducible, crisp at any zoom level, and render natively on GitHub.
"""

from __future__ import annotations

import html
from collections import defaultdict
from pathlib import Path

from verify_kpis import (
    DEFAULT_RAW_DIR,
    PROJECT_ROOT,
    CallRecord,
    build_full_summary,
    load_raw_records,
)

ASSETS_DIR = PROJECT_ROOT / "assets"

# Salla-inspired accessible palette
DARK_TEAL = "#004D5A"
TEAL = "#0D7A8A"
MINT = "#2ED1A2"
CORAL = "#E05263"
AMBER = "#E89B3C"
SLATE = "#475569"
LIGHT_BG = "#F8FAFC"
BORDER = "#CBD5E1"
TEXT_DARK = "#0F172A"
TEXT_MUTED = "#64748B"


def _esc(text: str) -> str:
    return html.escape(str(text))


def generate_monthly_trends_svg(summary: dict, out_path: Path) -> None:
    """Dual-panel SVG: (Left) Forecast vs Offered Calls; (Right) Simple vs Weighted ASA."""
    months = ["2022-02", "2022-03", "2022-04"]
    labels = ["February", "March", "April"]
    m_data = [summary["monthly"][m] for m in months]

    w, h = 960, 420
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
        '<defs><style>',
        'text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }',
        '</style></defs>',
        f'<rect width="{w}" height="{h}" rx="12" fill="#FFFFFF" stroke="{BORDER}" stroke-width="1"/>',
        # Header
        f'<rect x="0" y="0" width="{w}" height="56" rx="12" fill="{DARK_TEAL}"/>',
        f'<rect x="0" y="44" width="{w}" height="12" fill="{DARK_TEAL}"/>',
        f'<text x="24" y="34" fill="#FFFFFF" font-size="18" font-weight="700">'
        f'Monthly Demand vs. Forecast &amp; Weighted vs. Simple ASA (Feb–Apr 2022)</text>',
    ]

    # LEFT PANEL: Forecast vs Offered Calls
    px, py, pw, ph = 56, 105, 390, 230
    max_calls = 1_100_000
    lines.append(f'<text x="{px}" y="84" fill="{TEXT_DARK}" font-size="14" font-weight="700">Forecasted vs. Offered Calls (Millions)</text>')
    # Legend left
    lines.append(f'<rect x="{px+230}" y="73" width="12" height="12" rx="2" fill="{BORDER}"/>')
    lines.append(f'<text x="{px+247}" y="83" fill="{SLATE}" font-size="11">Forecasted</text>')
    lines.append(f'<rect x="{px+315}" y="73" width="12" height="12" rx="2" fill="{TEAL}"/>')
    lines.append(f'<text x="{px+332}" y="83" fill="{SLATE}" font-size="11">Offered</text>')

    for tick in [0, 250_000, 500_000, 750_000, 1_000_000]:
        ty = py + ph - (tick / max_calls) * ph
        lines.append(f'<line x1="{px}" y1="{ty:.1f}" x2="{px+pw}" y2="{ty:.1f}" stroke="#E2E8F0" stroke-dasharray="3,3"/>')
        lines.append(f'<text x="{px-8}" y="{ty+4:.1f}" text-anchor="end" fill="{TEXT_MUTED}" font-size="10">{tick/1e6:.2f}M</text>')

    bar_w = 40
    for i, (lbl, d) in enumerate(zip(labels, m_data)):
        cx = px + 65 + i * 130
        fh = (d["forecasted_calls"] / max_calls) * ph
        oh = (d["calls_offered"] / max_calls) * ph
        # Forecast bar
        lines.append(f'<rect x="{cx - bar_w - 3}" y="{py + ph - fh:.1f}" width="{bar_w}" height="{fh:.1f}" rx="4" fill="#94A3B8"/>')
        lines.append(f'<text x="{cx - bar_w/2 - 3:.1f}" y="{py + ph - fh - 6:.1f}" text-anchor="middle" fill="{SLATE}" font-size="10" font-weight="600">{d["forecasted_calls"]/1e6:.2f}M</text>')
        # Offered bar (highlight March)
        fill_o = CORAL if lbl == "March" else TEAL
        lines.append(f'<rect x="{cx + 3}" y="{py + ph - oh:.1f}" width="{bar_w}" height="{oh:.1f}" rx="4" fill="{fill_o}"/>')
        lines.append(f'<text x="{cx + bar_w/2 + 3:.1f}" y="{py + ph - oh - 6:.1f}" text-anchor="middle" fill="{fill_o}" font-size="10" font-weight="700">{d["calls_offered"]/1e6:.2f}M</text>')
        lines.append(f'<text x="{cx}" y="{py + ph + 18}" text-anchor="middle" fill="{TEXT_DARK}" font-size="12" font-weight="600">{lbl}</text>')
        lines.append(f'<text x="{cx}" y="{py + ph + 33}" text-anchor="middle" fill="{TEXT_MUTED}" font-size="10">Abn: {d["abandonment_rate_pct"]:.2f}%</text>')

    # Divider
    lines.append(f'<line x1="485" y1="75" x2="485" y2="375" stroke="{BORDER}" stroke-width="1"/>')

    # RIGHT PANEL: Simple Mean ASA vs Weighted ASA
    rx, ry, rw, rh = 535, 105, 390, 230
    max_asa = 24.0
    lines.append(f'<text x="{rx}" y="84" fill="{TEXT_DARK}" font-size="14" font-weight="700">Simple Mean ASA vs. Volume-Weighted ASA</text>')
    lines.append(f'<rect x="{rx+240}" y="73" width="12" height="12" rx="2" fill="{MINT}"/>')
    lines.append(f'<text x="{rx+257}" y="83" fill="{SLATE}" font-size="11">Simple</text>')
    lines.append(f'<rect x="{rx+305}" y="73" width="12" height="12" rx="2" fill="{DARK_TEAL}"/>')
    lines.append(f'<text x="{rx+322}" y="83" fill="{SLATE}" font-size="11">Weighted</text>')

    for tick in [0, 6, 12, 18, 24]:
        ty = ry + rh - (tick / max_asa) * rh
        lines.append(f'<line x1="{rx}" y1="{ty:.1f}" x2="{rx+rw}" y2="{ty:.1f}" stroke="#E2E8F0" stroke-dasharray="3,3"/>')
        lines.append(f'<text x="{rx-8}" y="{ty+4:.1f}" text-anchor="end" fill="{TEXT_MUTED}" font-size="10">{tick}</text>')

    for i, (lbl, d) in enumerate(zip(labels, m_data)):
        cx = rx + 65 + i * 130
        sh = (d["simple_mean_asa"] / max_asa) * rh
        wh = (d["weighted_asa"] / max_asa) * rh
        lines.append(f'<rect x="{cx - bar_w - 3}" y="{ry + rh - sh:.1f}" width="{bar_w}" height="{sh:.1f}" rx="4" fill="{MINT}"/>')
        lines.append(f'<text x="{cx - bar_w/2 - 3:.1f}" y="{ry + rh - sh - 6:.1f}" text-anchor="middle" fill="{TEAL}" font-size="10" font-weight="600">{d["simple_mean_asa"]:.2f}</text>')
        w_fill = CORAL if lbl == "March" else DARK_TEAL
        lines.append(f'<rect x="{cx + 3}" y="{ry + rh - wh:.1f}" width="{bar_w}" height="{wh:.1f}" rx="4" fill="{w_fill}"/>')
        lines.append(f'<text x="{cx + bar_w/2 + 3:.1f}" y="{ry + rh - wh - 6:.1f}" text-anchor="middle" fill="{w_fill}" font-size="10" font-weight="700">{d["weighted_asa"]:.2f}</text>')
        lines.append(f'<text x="{cx}" y="{ry + rh + 18}" text-anchor="middle" fill="{TEXT_DARK}" font-size="12" font-weight="600">{lbl}</text>')
        lines.append(f'<text x="{cx}" y="{ry + rh + 33}" text-anchor="middle" fill="{TEXT_MUTED}" font-size="10">SL: {d["service_level_pct"]:.2f}%</text>')

    # Footer note
    lines.append(
        f'<text x="24" y="402" fill="{TEXT_MUTED}" font-size="11">'
        f'Source: Verified raw CSVs (267 records). Overall Simple Mean ASA = 9.22 vs. Volume-Weighted ASA = 14.30 (+55.1%). '
        f'March accounted for 81.6% of all abandoned calls.</text>'
    )
    lines.append("</svg>")
    out_path.write_text("\n".join(lines), encoding="utf-8")


def generate_daily_crisis_svg(records: list[CallRecord], out_path: Path) -> None:
    """89-day daily abandoned calls timeline highlighting March 1–6 crisis window."""
    by_day = defaultdict(lambda: {"offered": 0, "abandoned": 0, "handled": 0, "answer_time": 0.0})
    for r in records:
        d = r.date.strftime("%Y-%m-%d")
        by_day[d]["offered"] += r.calls_offered
        by_day[d]["abandoned"] += r.calls_abandoned
        by_day[d]["handled"] += r.calls_handled
        by_day[d]["answer_time"] += r.answer_time

    days = sorted(by_day.keys())
    max_abn = max(by_day[d]["abandoned"] for d in days)
    y_max = 4500

    w, h = 960, 390
    px, py, pw, ph = 64, 92, 864, 220

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
        '<defs><style>text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }</style></defs>',
        f'<rect width="{w}" height="{h}" rx="12" fill="#FFFFFF" stroke="{BORDER}" stroke-width="1"/>',
        f'<rect x="0" y="0" width="{w}" height="56" rx="12" fill="{DARK_TEAL}"/>',
        f'<rect x="0" y="44" width="{w}" height="12" fill="{DARK_TEAL}"/>',
        f'<text x="24" y="34" fill="#FFFFFF" font-size="18" font-weight="700">'
        f'Daily Abandoned Calls Timeline — The March 1–6 Crisis Window (89 Days)</text>',
    ]

    # Gridlines
    for tick in [0, 1000, 2000, 3000, 4000]:
        ty = py + ph - (tick / y_max) * ph
        lines.append(f'<line x1="{px}" y1="{ty:.1f}" x2="{px+pw}" y2="{ty:.1f}" stroke="#E2E8F0" stroke-dasharray="3,3"/>')
        lines.append(f'<text x="{px-8}" y="{ty+4:.1f}" text-anchor="end" fill="{TEXT_MUTED}" font-size="10">{tick:,}</text>')

    step = pw / len(days)
    bar_w = max(5.0, step - 2.0)

    # Highlight March 1–6 window background
    m1_idx = days.index("2022-03-01")
    m6_idx = days.index("2022-03-06")
    hx = px + m1_idx * step - 2
    hw = (m6_idx - m1_idx + 1) * step + 4
    lines.append(f'<rect x="{hx:.1f}" y="{py}" width="{hw:.1f}" height="{ph}" fill="#FEE2E2" opacity="0.65"/>')

    # Draw bars
    for i, d in enumerate(days):
        val = by_day[d]["abandoned"]
        bh = (val / y_max) * ph
        bx = px + i * step
        by = py + ph - bh
        is_crisis = "2022-03-01" <= d <= "2022-03-06"
        color = CORAL if is_crisis else (AMBER if val >= 500 else TEAL)
        lines.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" rx="1.5" fill="{color}"/>')

    # X-axis month markers
    for d_mark, lbl in [("2022-02-01", "Feb 1"), ("2022-02-15", "Feb 15"), ("2022-03-01", "Mar 1"),
                        ("2022-03-15", "Mar 15"), ("2022-04-01", "Apr 1"), ("2022-04-15", "Apr 15"),
                        ("2022-04-30", "Apr 30")]:
        idx = days.index(d_mark)
        mx = px + idx * step + bar_w / 2
        lines.append(f'<text x="{mx:.1f}" y="{py + ph + 18}" text-anchor="middle" fill="{SLATE}" font-size="11" font-weight="600">{lbl}</text>')

    # Callout box for March 1–6
    lines.append(f'<rect x="{hx + hw + 14:.1f}" y="{py + 8}" width="310" height="72" rx="8" fill="#FEF2F2" stroke="{CORAL}" stroke-width="1.2"/>')
    lines.append(f'<text x="{hx + hw + 26:.1f}" y="{py + 28}" fill="{CORAL}" font-size="12" font-weight="700">March 1–6 Crisis Window (6 Days)</text>')
    lines.append(f'<text x="{hx + hw + 26:.1f}" y="{py + 46}" fill="{TEXT_DARK}" font-size="11">13,659 abandoned calls (59.3% of 3-month total)</text>')
    lines.append(f'<text x="{hx + hw + 26:.1f}" y="{py + 63}" fill="{SLATE}" font-size="11">Peak: Mar 5 = 4,163 abandoned | Weighted ASA = 73.42</text>')

    # Secondary spike annotation (Mar 24)
    m24_idx = days.index("2022-03-24")
    m24_x = px + m24_idx * step + bar_w / 2
    m24_y = py + ph - (by_day["2022-03-24"]["abandoned"] / y_max) * ph
    lines.append(f'<text x="{m24_x:.1f}" y="{m24_y - 8:.1f}" text-anchor="middle" fill="{AMBER}" font-size="10" font-weight="700">Mar 24 (951)</text>')

    lines.append(
        f'<text x="24" y="368" fill="{TEXT_MUTED}" font-size="11">'
        f'Source: Daily sum of Calls Abandon across Projects A, B &amp; C (max single day: {max_abn:,} on 2022-03-05). '
        f'Amber bars indicate secondary spikes (&gt;= 500 abandoned/day).</text>'
    )
    lines.append("</svg>")
    out_path.write_text("\n".join(lines), encoding="utf-8")


def generate_project_comparison_svg(summary: dict, out_path: Path) -> None:
    """Horizontal bar comparison across Projects A, B & C (best-practice alternative to pie charts)."""
    projects = ["Project B", "Project A", "Project C"]
    p_data = [summary["projects"][p] for p in projects]

    w, h = 960, 360
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
        '<defs><style>text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }</style></defs>',
        f'<rect width="{w}" height="{h}" rx="12" fill="#FFFFFF" stroke="{BORDER}" stroke-width="1"/>',
        f'<rect x="0" y="0" width="{w}" height="56" rx="12" fill="{DARK_TEAL}"/>',
        f'<rect x="0" y="44" width="{w}" height="12" fill="{DARK_TEAL}"/>',
        f'<text x="24" y="34" fill="#FFFFFF" font-size="18" font-weight="700">'
        f'Project-Level Performance Comparison (Replacing Pie-Chart Rate Comparisons)</text>',
    ]

    # Panel 1: Share of Offered vs Share of Abandoned
    lines.append(f'<text x="36" y="88" fill="{TEXT_DARK}" font-size="14" font-weight="700">Volume Share vs. Abandonment Share (%)</text>')
    lines.append(f'<rect x="330" y="77" width="12" height="12" rx="2" fill="{TEAL}"/>')
    lines.append(f'<text x="347" y="87" fill="{SLATE}" font-size="11">Offered %</text>')
    lines.append(f'<rect x="412" y="77" width="12" height="12" rx="2" fill="{CORAL}"/>')
    lines.append(f'<text x="429" y="87" fill="{SLATE}" font-size="11">Abandoned %</text>')

    max_bar = 310
    for i, (p_name, d) in enumerate(zip(projects, p_data)):
        y0 = 115 + i * 70
        lines.append(f'<text x="36" y="{y0+16}" fill="{TEXT_DARK}" font-size="13" font-weight="700">{p_name}</text>')
        lines.append(f'<text x="36" y="{y0+33}" fill="{TEXT_MUTED}" font-size="10">{d["calls_offered"]:,} calls</text>')
        w_off = (d["share_of_offered_pct"] / 75.0) * max_bar
        w_abn = (d["share_of_abandoned_pct"] / 75.0) * max_bar
        lines.append(f'<rect x="128" y="{y0+2}" width="{w_off:.1f}" height="18" rx="4" fill="{TEAL}"/>')
        lines.append(f'<text x="{134 + w_off:.1f}" y="{y0+15}" fill="{TEAL}" font-size="11" font-weight="700">{d["share_of_offered_pct"]:.1f}%</text>')
        lines.append(f'<rect x="128" y="{y0+24}" width="{w_abn:.1f}" height="18" rx="4" fill="{CORAL}"/>')
        lines.append(f'<text x="{134 + w_abn:.1f}" y="{y0+37}" fill="{CORAL}" font-size="11" font-weight="700">{d["share_of_abandoned_pct"]:.1f}% ({d["calls_abandoned"]:,})</text>')

    # Divider
    lines.append(f'<line x1="510" y1="75" x2="510" y2="320" stroke="{BORDER}" stroke-width="1"/>')

    # Panel 2: Service Level & Weighted ASA
    lines.append(f'<text x="536" y="88" fill="{TEXT_DARK}" font-size="14" font-weight="700">Service Level (%) &amp; Weighted ASA</text>')
    for i, (p_name, d) in enumerate(zip(projects, p_data)):
        y0 = 115 + i * 70
        lines.append(f'<text x="536" y="{y0+16}" fill="{TEXT_DARK}" font-size="13" font-weight="700">{p_name}</text>')
        lines.append(f'<text x="536" y="{y0+33}" fill="{TEXT_MUTED}" font-size="10">Eff: {d["efficiency_pct"]:.1f}%</text>')
        w_sl = (d["service_level_pct"] / 100.0) * 260
        sl_col = MINT if d["service_level_pct"] >= 94 else (TEAL if d["service_level_pct"] >= 91 else AMBER)
        lines.append(f'<rect x="625" y="{y0+2}" width="260" height="18" rx="4" fill="#E2E8F0"/>')
        lines.append(f'<rect x="625" y="{y0+2}" width="{w_sl:.1f}" height="18" rx="4" fill="{sl_col}"/>')
        lines.append(f'<text x="893" y="{y0+15}" fill="{TEXT_DARK}" font-size="11" font-weight="700">{d["service_level_pct"]:.2f}%</text>')
        lines.append(
            f'<text x="625" y="{y0+37}" fill="{SLATE}" font-size="11">'
            f'Weighted ASA: <tspan font-weight="700" fill="{DARK_TEAL}">{d["weighted_asa"]:.2f}</tspan>  ·  '
            f'Abandonment Rate: <tspan font-weight="700" fill="{CORAL}">{d["abandonment_rate_pct"]:.2f}%</tspan></text>'
        )

    lines.append(
        f'<text x="24" y="342" fill="{TEXT_MUTED}" font-size="11">'
        f'Key Insight: Project B carries 51.6% of call volume but accounts for 64.8% of all abandoned calls (14,942) and highest Weighted ASA (15.86).</text>'
    )
    lines.append("</svg>")
    out_path.write_text("\n".join(lines), encoding="utf-8")


def generate_architecture_svg(out_path: Path) -> None:
    """Clean system architecture diagram for Power BI + Python verification pipeline."""
    w, h = 960, 310
    boxes = [
        (24, 92, 165, 130, "#E0F2FE", TEAL, "1. Raw Data Layer", [
            "3 Monthly CSVs",
            "Feb (84) · Mar (93)",
            "Apr (90) = 267 rows",
            "Projects A, B & C",
        ]),
        (214, 92, 165, 130, "#ECFDF5", "#059669", "2. Power Query / ETL", [
            "Union 3 CSV Sources",
            "Type & Date Parsing",
            "Standardize Month",
            "Python Clean Export",
        ]),
        (404, 92, 165, 130, "#F0FDFA", DARK_TEAL, "3. Semantic Model", [
            "Sallah Project Fact",
            "DAX KPI Measures",
            "What-If Parameters",
            "Weighted ASA Audit",
        ]),
        (594, 92, 165, 130, "#FEF3C7", "#B45309", "4. Power BI Report", [
            "Home Navigation",
            "Executive Overview",
            "Agent Drill-Down",
            "What-If Simulator",
        ]),
        (784, 92, 152, 130, "#F1F5F9", SLATE, "5. QA & Governance", [
            "verify_kpis.py CLI",
            "unittest Suite",
            "SVG Chart Exports",
            "Audit & Docs",
        ]),
    ]

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
        '<defs><style>text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }</style>',
        f'<marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
        f'<path d="M 0 1 L 10 5 L 0 9 z" fill="{SLATE}"/></marker></defs>',
        f'<rect width="{w}" height="{h}" rx="12" fill="#FFFFFF" stroke="{BORDER}" stroke-width="1"/>',
        f'<rect x="0" y="0" width="{w}" height="56" rx="12" fill="{DARK_TEAL}"/>',
        f'<rect x="0" y="44" width="{w}" height="12" fill="{DARK_TEAL}"/>',
        f'<text x="24" y="34" fill="#FFFFFF" font-size="18" font-weight="700">'
        f'Salla Call Center Analytics — End-to-End BI &amp; Verification Architecture</text>',
    ]

    for idx, (x, y, bw, bh, bg, accent, title, items) in enumerate(boxes):
        lines.append(f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="8" fill="{bg}" stroke="{accent}" stroke-width="1.5"/>')
        lines.append(f'<rect x="{x}" y="{y}" width="{bw}" height="30" rx="8" fill="{accent}"/>')
        lines.append(f'<rect x="{x}" y="{y+20}" width="{bw}" height="10" fill="{accent}"/>')
        lines.append(f'<text x="{x + bw/2:.1f}" y="{y+20}" text-anchor="middle" fill="#FFFFFF" font-size="12" font-weight="700">{_esc(title)}</text>')
        for j, item in enumerate(items):
            lines.append(f'<text x="{x+12}" y="{y+52 + j*20}" fill="{TEXT_DARK}" font-size="11">• {_esc(item)}</text>')
        if idx < len(boxes) - 1:
            nx = boxes[idx + 1][0]
            lines.append(f'<line x1="{x+bw}" y1="{y+bh/2:.1f}" x2="{nx-2}" y2="{y+bh/2:.1f}" stroke="{SLATE}" stroke-width="2" marker-end="url(#arrow)"/>')

    lines.append(
        f'<text x="24" y="270" fill="{SLATE}" font-size="11">'
        f'Reproducible Dual-Track Architecture: Power BI Desktop provides interactive executive exploration (dashboard/Salla.pbix), '
        f'while Python (analysis/verify_kpis.py + tests/)</text>'
    )
    lines.append(
        f'<text x="24" y="288" fill="{SLATE}" font-size="11">'
        f'independently validates every KPI, catches unweighted-average distortions, exports cleaned data, and verifies repository integrity.</text>'
    )
    lines.append("</svg>")
    out_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    records, files_loaded = load_raw_records(DEFAULT_RAW_DIR)
    summary = build_full_summary(records, files_loaded)

    outputs = [
        ASSETS_DIR / "monthly_performance_trends.svg",
        ASSETS_DIR / "daily_crisis_timeline.svg",
        ASSETS_DIR / "project_comparison.svg",
        ASSETS_DIR / "architecture_diagram.svg",
    ]
    generate_monthly_trends_svg(summary, outputs[0])
    generate_daily_crisis_svg(records, outputs[1])
    generate_project_comparison_svg(summary, outputs[2])
    generate_architecture_svg(outputs[3])

    for p in outputs:
        print(f"[CHART] Generated {p.relative_to(PROJECT_ROOT)} ({p.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
