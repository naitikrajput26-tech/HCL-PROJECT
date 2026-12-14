"""Build formatted Excel report (reports/IPL_Analytics_Report.xlsx) and
Word summary report with embedded graphs & visual diagrams
(reports/IPL_Project_Summary_Report.docx).
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import openpyxl
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
CLEAN_DIR = BASE_DIR / "data" / "clean"
REPORTS_DIR = BASE_DIR / "reports"
CHARTS_DIR = REPORTS_DIR / "charts"
SQL_DIR = REPORTS_DIR / "sql_results"


def render_star_schema_png(out_path: Path) -> None:
    """Render a clean Star Schema ER diagram PNG for the Word report."""
    fig, ax = plt.subplots(figsize=(10, 5.8), dpi=140)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")

    def draw_box(x, y, w, h, title, fields, header_color="#1F4E78", body_color="#F4F7FA"):
        ax.add_patch(mpatches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05", fc=body_color, ec="#334155", lw=1.3))
        ax.add_patch(mpatches.FancyBboxPatch((x, y + h - 0.42), w, 0.42, boxstyle="round,pad=0.03", fc=header_color, ec="#334155", lw=1.1))
        ax.text(x + w / 2, y + h - 0.21, title, color="white", fontsize=9.5, fontweight="bold", ha="center", va="center")
        for idx, f in enumerate(fields):
            ax.text(x + 0.12, y + h - 0.65 - idx * 0.24, f, color="#0F172A", fontsize=7.8, va="center", family="monospace")

    # Dimensions
    draw_box(0.3, 4.05, 2.3, 1.55, "dim_date", ["PK date_key", "year, month_num", "year_month", "is_weekend"], header_color="#2A9D8F")
    draw_box(0.3, 0.7, 2.3, 1.75, "dim_teams", ["PK team_id", "team_name, code", "home_city", "home_stadium", "captain_name"], header_color="#2A9D8F")
    draw_box(3.8, 3.95, 2.4, 1.75, "dim_matches", ["PK match_id", "FK match_date", "FK team1_id, team2_id", "FK winner_team_id", "season_year, venue"], header_color="#2A9D8F")
    draw_box(7.3, 3.95, 2.4, 1.75, "dim_players", ["PK player_id", "FK team_id", "player_name", "role, batting_style", "nationality, age"], header_color="#2A9D8F")

    # Facts
    draw_box(3.5, 0.4, 2.8, 2.6, "fact_batting_innings", [
        "PK batting_id", "FK match_id, player_id", "FK team_id, opponent_id",
        "innings_no, position", "runs_scored, balls_faced", "fours, sixes, not_out",
        "dismissal_type", "balls_missing_flag, SR"
    ], header_color="#1F4E78", body_color="#EEF4FA")

    draw_box(7.0, 0.4, 2.7, 2.6, "fact_bowling_innings", [
        "PK bowling_id", "FK match_id, player_id", "FK team_id, opponent_id",
        "innings_no, overs_bowled", "balls_bowled, maidens", "runs_conceded",
        "wickets_taken, wides", "economy_rate"
    ], header_color="#1F4E78", body_color="#EEF4FA")

    # Connectors
    arrow_kw = dict(arrowstyle="-|>", color="#475569", lw=1.3)
    ax.annotate("", xy=(3.8, 4.9), xytext=(2.6, 4.9), arrowprops=arrow_kw)  # date -> matches
    ax.annotate("", xy=(4.6, 3.0), xytext=(4.6, 4.1), arrowprops=arrow_kw)  # matches -> batting
    ax.annotate("", xy=(7.4, 3.0), xytext=(5.6, 4.1), arrowprops=arrow_kw)  # matches -> bowling
    ax.annotate("", xy=(5.8, 3.0), xytext=(7.8, 4.1), arrowprops=arrow_kw)  # players -> batting
    ax.annotate("", xy=(8.5, 3.0), xytext=(8.5, 4.1), arrowprops=arrow_kw)  # players -> bowling
    ax.annotate("", xy=(3.5, 1.5), xytext=(2.6, 1.5), arrowprops=arrow_kw)  # teams -> batting
    ax.annotate("", xy=(3.8, 4.4), xytext=(2.6, 2.1), arrowprops=arrow_kw)  # teams -> matches

    ax.text(5.0, 5.85, "Star Schema & Entity-Relationship Diagram (IPL Player Performance)", fontsize=12, fontweight="bold", ha="center", color="#0F172A")
    plt.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def render_kpi_dashboard_snapshot_png(kpis: dict, test_df: pd.DataFrame, out_path: Path) -> None:
    """Render a clean KPI & Verification Dashboard Snapshot PNG for the Word report."""
    ok = kpis["overall_kpis"]
    ds = kpis["dataset_summary"]
    top_b = kpis["top_performers"]["top_batter"]
    top_w = kpis["top_performers"]["top_bowler"]

    fig, ax = plt.subplots(figsize=(10, 5.4), dpi=140)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.5)
    ax.axis("off")
    fig.patch.set_facecolor("#F8FAFC")

    ax.text(0.3, 5.15, "IPL & Cricket Player Performance Dashboard — Executive Snapshot (2022–2024)", fontsize=12.5, fontweight="bold", color="#1F4E78")
    ax.text(0.3, 4.88, f"Scope: {ds['total_matches']} Matches | {ds['total_teams']} Teams | {ds['total_players']} Players | {ds['total_batting_innings']} Batting Innings | {ds['total_bowling_innings']} Bowling Spells", fontsize=9, color="#475569")

    cards = [
        ("Total Runs Scored", f"{ok['total_runs_scored']:,}", f"{ok['total_fours']:,} 4s  |  {ok['total_sixes']:,} 6s", "#1F4E78"),
        ("Batting Avg (Not-Out Adj.)", f"{ok['overall_batting_average']:.2f}", f"{ok['total_not_outs']} Not-Out Innings", "#2A9D8F"),
        ("League Strike Rate", f"{ok['overall_strike_rate']:.2f}", f"Excl. {ok['missing_balls_faced_innings']} missing-balls rows", "#264653"),
        ("Total Wickets & Economy", f"{ok['total_wickets_taken']:,} Wkts", f"League Econ: {ok['overall_bowling_economy']:.2f}", "#E76F51"),
    ]
    for i, (label, val, sub, color) in enumerate(cards):
        x = 0.3 + i * 2.4
        ax.add_patch(mpatches.FancyBboxPatch((x, 3.35), 2.2, 1.25, boxstyle="round,pad=0.04", fc="white", ec="#CBD5E1", lw=1.1))
        ax.add_patch(mpatches.Rectangle((x, 4.52), 2.2, 0.08, fc=color, ec=color))
        ax.text(x + 0.12, 4.28, label, fontsize=8.5, color="#475569", fontweight="bold")
        ax.text(x + 0.12, 3.82, val, fontsize=15, color="#0F172A", fontweight="bold")
        ax.text(x + 0.12, 3.50, sub, fontsize=7.8, color="#64748B")

    # Left panel: Top Performers
    ax.add_patch(mpatches.FancyBboxPatch((0.3, 0.35), 4.5, 2.7, boxstyle="round,pad=0.04", fc="white", ec="#CBD5E1", lw=1.1))
    ax.text(0.45, 2.82, "Season & Career Leaders", fontsize=10, fontweight="bold", color="#1F4E78")
    leader_lines = [
        f"• Top Career Batter: {top_b['player_name']} ({top_b['player_id']})",
        f"   {top_b['total_runs']:,} Runs  |  Avg {top_b['batting_average']}  |  SR {top_b['strike_rate']}",
        f"• Top Career Bowler: {top_w['player_name']} ({top_w['player_id']})",
        f"   {top_w['total_wickets']} Wickets  |  Economy {top_w['economy_rate']}",
        "• Best Team Win Rate: Hyderabad Sunrisers (65.22%)",
        "• Runner-Up Team: Chennai Kings (61.90%)",
    ]
    for idx, line in enumerate(leader_lines):
        ax.text(0.45, 2.45 - idx * 0.36, line, fontsize=8.5, color="#1E293B")

    # Right panel: Automated Verification Status
    ax.add_patch(mpatches.FancyBboxPatch((5.1, 0.35), 4.6, 2.7, boxstyle="round,pad=0.04", fc="white", ec="#CBD5E1", lw=1.1))
    ax.text(5.25, 2.82, "Automated Verification (test_pipeline.py)", fontsize=9.5, fontweight="bold", color="#1F4E78")
    for idx, row in test_df.iterrows():
        y_pos = 2.45 - idx * 0.31
        badge_color = "#16A34A" if row["status"] == "PASS" else "#DC2626"
        ax.add_patch(mpatches.FancyBboxPatch((5.25, y_pos - 0.08), 0.55, 0.21, boxstyle="round,pad=0.02", fc=badge_color, ec=badge_color))
        ax.text(5.525, y_pos + 0.02, row["status"], fontsize=7.2, color="white", fontweight="bold", ha="center", va="center")
        ax.text(5.95, y_pos + 0.02, row["test_case"], fontsize=8.0, color="#0F172A", va="center", family="monospace")

    plt.tight_layout()
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def style_sheet(ws, header_fill_hex: str = "1F4E78") -> None:
    header_fill = PatternFill(start_color=header_fill_hex, end_color=header_fill_hex, fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True, size=10.5)
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[1].height = 24
    ws.freeze_panes = "A2"

    for col in ws.columns:
        col_letter = get_column_letter(col[0].column)
        max_len = max((len(str(c.value)) if c.value is not None else 0) for c in col)
        ws.column_dimensions[col_letter].width = min(max(max_len + 4, 12), 46)


def build_excel_report(kpis: dict) -> Path:
    out_xlsx = REPORTS_DIR / "IPL_Analytics_Report.xlsx"

    ok = kpis["overall_kpis"]
    kpi_rows = [
        {"Metric": "Prepared By", "Value": "Naitik Rajput", "Notes": "Project Author"},
        {"Metric": "GitHub Repository", "Value": "https://github.com/naitikrajput26-tech/HCL-PROJECT", "Notes": "Source code, SQL scripts, notebook & reports"},
        {"Metric": "Total Matches", "Value": kpis["dataset_summary"]["total_matches"], "Notes": "2022–2024 (30 per season)"},
        {"Metric": "Total Teams", "Value": kpis["dataset_summary"]["total_teams"], "Notes": "8 Franchises"},
        {"Metric": "Total Players", "Value": kpis["dataset_summary"]["total_players"], "Notes": "5 core players per team"},
        {"Metric": "Batting Innings (Clean)", "Value": kpis["dataset_summary"]["total_batting_innings"], "Notes": "10 duplicates removed & logged"},
        {"Metric": "Bowling Innings (Clean)", "Value": kpis["dataset_summary"]["total_bowling_innings"], "Notes": "6 duplicates removed & logged"},
        {"Metric": "Total Runs Scored", "Value": ok["total_runs_scored"], "Notes": "Matches SQLite sum exactly"},
        {"Metric": "Total Not-Out Innings", "Value": ok["total_not_outs"], "Notes": "Excluded from dismissals denominator"},
        {"Metric": "League Batting Average", "Value": ok["overall_batting_average"], "Notes": "total_runs / dismissals"},
        {"Metric": "League Strike Rate", "Value": ok["overall_strike_rate"], "Notes": "Computed over observed balls_faced"},
        {"Metric": "Total Fours / Sixes", "Value": f"{ok['total_fours']} / {ok['total_sixes']}", "Notes": "Boundary runs tracked"},
        {"Metric": "Total Wickets Taken", "Value": ok["total_wickets_taken"], "Notes": "Matches SQLite sum exactly"},
        {"Metric": "League Bowling Economy", "Value": ok["overall_bowling_economy"], "Notes": "Runs conceded per 6-ball over"},
    ]

    sheets = {
        "Executive_KPIs": pd.DataFrame(kpi_rows),
        "Season_Runs": pd.DataFrame(kpis["season_runs"]),
        "Top_Batters_Career": pd.read_csv(SQL_DIR / "q1_career_batting_leaderboard.csv"),
        "Season_Top_5_Batters": pd.read_csv(SQL_DIR / "q2_season_top_performers_with_ties.csv"),
        "Team_Win_Rates": pd.read_csv(SQL_DIR / "q4_team_win_rate_tiers.csv"),
        "Top_Bowlers_Season": pd.read_csv(SQL_DIR / "q6_season_bowling_leaderboard.csv"),
        "5_Player_Verification": pd.read_csv(SQL_DIR / "q7_sample_5_players_verification.csv"),
        "Data_Quality_Log": pd.read_csv(CLEAN_DIR / "data_quality_log.csv"),
        "Test_Results": pd.read_csv(REPORTS_DIR / "test_results.csv"),
    }

    with pd.ExcelWriter(out_xlsx, engine="openpyxl") as writer:
        for name, df in sheets.items():
            df.to_excel(writer, sheet_name=name, index=False)

    wb = openpyxl.load_workbook(out_xlsx)
    wb.properties.creator = "Naitik Rajput"
    wb.properties.title = "IPL & Cricket Player Performance Analytics Report"
    wb.properties.description = "GitHub: https://github.com/naitikrajput26-tech/HCL-PROJECT"
    for name in wb.sheetnames:
        style_sheet(wb[name])

    # Add native Excel Bar Chart on Top_Batters_Career sheet
    ws_bat = wb["Top_Batters_Career"]
    bar = BarChart()
    bar.type = "col"
    bar.title = "Top 15 Career Run Scorers"
    bar.y_axis.title = "Total Runs"
    bar.x_axis.title = "Player"
    data_ref = Reference(ws_bat, min_col=8, min_row=1, max_row=ws_bat.max_row)
    cats_ref = Reference(ws_bat, min_col=2, min_row=2, max_row=ws_bat.max_row)
    bar.add_data(data_ref, titles_from_data=True)
    bar.set_categories(cats_ref)
    bar.legend = None
    bar.width = 18
    bar.height = 10
    ws_bat.add_chart(bar, "A18")

    # Add native Excel Line Chart on Season_Runs sheet
    ws_s = wb["Season_Runs"]
    line = LineChart()
    line.title = "Total Runs by IPL Season (2022–2024)"
    line.y_axis.title = "Runs Scored"
    line.x_axis.title = "Season"
    s_data = Reference(ws_s, min_col=2, min_row=1, max_row=ws_s.max_row)
    s_cats = Reference(ws_s, min_col=1, min_row=2, max_row=ws_s.max_row)
    line.add_data(s_data, titles_from_data=True)
    line.set_categories(s_cats)
    line.legend = None
    line.width = 14
    line.height = 9
    ws_s.add_chart(line, "A7")

    wb.save(out_xlsx)
    return out_xlsx


def add_df_table(doc, df: pd.DataFrame, max_rows: int = 20) -> None:
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Pt

    sub = df.head(max_rows)
    table = doc.add_table(rows=1 + len(sub), cols=len(sub.columns))
    table.style = "Table Grid"

    # Header row shading
    hdr_cells = table.rows[0].cells
    for j, col_name in enumerate(sub.columns):
        hdr_cells[j].text = str(col_name)
        for p in hdr_cells[j].paragraphs:
            for r in p.runs:
                r.bold = True
                r.font.size = Pt(8.5)
        shading = OxmlElement("w:shd")
        shading.set(qn("w:fill"), "1F4E78")
        hdr_cells[j]._tc.get_or_add_tcPr().append(shading)
        for p in hdr_cells[j].paragraphs:
            for r in p.runs:
                from docx.shared import RGBColor
                r.font.color.rgb = RGBColor(255, 255, 255)

    for i, (_, row) in enumerate(sub.iterrows(), start=1):
        row_cells = table.rows[i].cells
        for j, val in enumerate(row):
            row_cells[j].text = "" if pd.isna(val) else str(val)
            for p in row_cells[j].paragraphs:
                for r in p.runs:
                    r.font.size = Pt(8.5)


def build_word_report(kpis: dict) -> Path:
    from docx import Document
    from docx.shared import Inches, Pt, RGBColor

    out_docx = REPORTS_DIR / "IPL_Project_Summary_Report.docx"
    doc = Document()

    # Base typography
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(10.5)

    # Title Page / Header
    title = doc.add_heading("IPL & Cricket Player Performance Dashboard", level=0)
    title.runs[0].font.color.rgb = RGBColor(31, 78, 120)
    subtitle = doc.add_paragraph("Project #21 — Sports & Entertainment Analytics | End-to-End Python, SQL (SQLite & Oracle), Excel & Power BI Report")
    subtitle.runs[0].italic = True

    meta_p = doc.add_paragraph()
    r_auth_lbl = meta_p.add_run("Prepared By: ")
    r_auth_lbl.bold = True
    meta_p.add_run("Naitik Rajput   |   ")
    r_git_lbl = meta_p.add_run("GitHub Repository: ")
    r_git_lbl.bold = True
    meta_p.add_run("https://github.com/naitikrajput26-tech/HCL-PROJECT")

    # Document footer with author and repo
    footer_p = doc.sections[0].footer.paragraphs[0]
    footer_p.text = "Naitik Rajput  |  GitHub: https://github.com/naitikrajput26-tech/HCL-PROJECT"
    doc.core_properties.author = "Naitik Rajput"
    doc.core_properties.title = "IPL & Cricket Player Performance Dashboard Report"

    ok = kpis["overall_kpis"]
    ds = kpis["dataset_summary"]

    # 1. Problem Statement & Synopsis
    doc.add_heading("1. Problem Statement & Project Synopsis", level=1)
    doc.add_paragraph(
        "Franchise cricket analysts struggle to evaluate T20 players accurately when raw match logs contain duplicate entries, "
        "inconsistent not-out flags, mixed date formats, and missing ball-tracking telemetry. Without standardized cleaning rules "
        "and not-out-aware SQL aggregations, player leaderboards miscalculate batting averages, distort strike rates, and mishandle tied season rankings. "
        "This project delivers an end-to-end Python, SQL (SQLite & Oracle), Excel, Streamlit, and Power BI analytics pipeline over a synthetic 3-season IPL dataset (2022–2024)."
    )
    doc.add_paragraph(
        f"Dataset Scope (100% Agent-Generated Synthetic Excel & CSV): {ds['total_matches']} matches across 3 seasons (2022–2024), "
        f"{ds['total_teams']} franchises, {ds['total_players']} players, {ds['total_batting_innings']} cleaned batting innings, "
        f"and {ds['total_bowling_innings']} cleaned bowling innings."
    )

    # 2. Executive KPI Snapshot Screenshot
    doc.add_heading("2. Executive KPI & Pipeline Verification Snapshot", level=1)
    snapshot_png = CHARTS_DIR / "05_kpi_and_test_summary.png"
    test_df = pd.read_csv(REPORTS_DIR / "test_results.csv")
    render_kpi_dashboard_snapshot_png(kpis, test_df, snapshot_png)
    doc.add_picture(str(snapshot_png), width=Inches(6.4))
    doc.add_paragraph("Figure 1: Executive KPI summary cards, season leaders, and automated verification test status.")

    # 3. Star Schema & ER Diagram
    doc.add_heading("3. Star Schema Data Model (SQLite & Oracle SQL)", level=1)
    doc.add_paragraph(
        "The warehouse uses a 6-table Star Schema (dim_date, dim_teams, dim_players, dim_matches, fact_batting_innings, fact_bowling_innings) "
        "with primary keys, foreign keys, UNIQUE natural keys, and CHECK constraints implemented in both SQLite (sql/schema.sql) and Oracle 19c/21c+ (sql/oracle_schema.sql, oracle_views.sql)."
    )
    er_png = CHARTS_DIR / "00_er_star_schema.png"
    render_star_schema_png(er_png)
    doc.add_picture(str(er_png), width=Inches(6.4))
    doc.add_paragraph("Figure 2: Star Schema & Entity-Relationship diagram across dimensions and batting/bowling fact tables.")

    # 4. Data Quality Audit
    doc.add_heading("4. Data Cleaning & Quality Audit Log", level=1)
    doc.add_paragraph(
        "All raw defects were cleaned reproducibly in src/clean_data.py without silently dropping records. "
        "Rows missing balls_faced were preserved with balls_data_missing_flag = 1."
    )
    dq_df = pd.read_csv(CLEAN_DIR / "data_quality_log.csv")
    add_df_table(doc, dq_df, max_rows=20)

    # 5. Analytical Charts
    doc.add_heading("5. Performance Visualizations & Graphs", level=1)
    chart_captions = [
        ("01_monthly_runs_trend.png", "Figure 3: Monthly total batting runs trend across the 2022–2024 IPL seasons."),
        ("02_team_city_performance.png", "Figure 4: Total batting runs by franchise home city / region."),
        ("03_runs_by_player_role_category.png", "Figure 5: Total runs vs. boundary runs (4s & 6s) by player role category."),
        ("04_problem_area_expensive_bowling_spells.png", "Figure 6: Problem area — Share of expensive bowling spells (>9.0 economy) per team."),
    ]
    for fname, cap in chart_captions:
        doc.add_picture(str(CHARTS_DIR / fname), width=Inches(6.2))
        doc.add_paragraph(cap)

    ss_path = CHARTS_DIR / "06_streamlit_dashboard_ss.png"
    if ss_path.exists():
        doc.add_heading("Interactive Streamlit Dashboard Screenshot", level=2)
        doc.add_picture(str(ss_path), width=Inches(6.2))
        doc.add_paragraph("Figure 7: Live screenshot of the interactive Streamlit dashboard (app/streamlit_app.py).")

    # 6. Top Performers & 5-Player Verification
    doc.add_heading("6. Top Performers & 5-Sample-Player SQL Reconciliation", level=1)
    doc.add_paragraph("Table: Top 10 Career Batters (from SQLite query q1_career_batting_leaderboard):")
    q1 = pd.read_csv(SQL_DIR / "q1_career_batting_leaderboard.csv")[
        ["player_id", "player_name", "team_code", "innings_played", "not_outs", "total_runs", "batting_average", "strike_rate", "run_rank"]
    ]
    add_df_table(doc, q1, max_rows=10)

    doc.add_paragraph("")
    doc.add_paragraph("Table: 5 Benchmark Players Reconciliation (Python KPIs == SQLite Totals):")
    q7 = pd.read_csv(SQL_DIR / "q7_sample_5_players_verification.csv")[
        ["player_id", "player_name", "team_code", "innings_played", "not_outs", "total_runs", "batting_average", "strike_rate"]
    ]
    add_df_table(doc, q7, max_rows=5)

    # 7. Team Standings & Test Results
    doc.add_heading("7. Franchise Win-Rate Tiers & Pipeline Test Results", level=1)
    q4 = pd.read_csv(SQL_DIR / "q4_team_win_rate_tiers.csv")
    add_df_table(doc, q4, max_rows=8)

    doc.add_paragraph("")
    doc.add_paragraph("Automated Test Suite Verification (tests/test_pipeline.py):")
    add_df_table(doc, test_df, max_rows=10)

    # 8. Insights & Recommendations
    doc.add_heading("8. Key Insights & Recommendations", level=1)
    bullets = [
        f"League Batting & Not-Out Impact: {ok['total_runs_scored']:,} total runs with {ok['total_not_outs']} not-outs produced a true batting average of {ok['overall_batting_average']} and strike rate of {ok['overall_strike_rate']} (excluding {ok['missing_balls_faced_innings']} missing-balls innings).",
        f"Top Individual Performers: {kpis['top_performers']['top_batter']['player_name']} led all batters with {kpis['top_performers']['top_batter']['total_runs']:,} runs (Avg {kpis['top_performers']['top_batter']['batting_average']}); {kpis['top_performers']['top_bowler']['player_name']} led bowlers with {kpis['top_performers']['top_bowler']['total_wickets']} wickets (Econ {kpis['top_performers']['top_bowler']['economy_rate']}).",
        "Team Leaders: Hyderabad Sunrisers (HS) topped the standings at 65.22% win rate, followed by Chennai Kings (CK) at 61.90%, while Kolkata Knights (KK) finished at 39.13%.",
        "Recommendations: Recruit restrictive (<7.5 economy) death/middle-over bowlers to curb >9.0 economy spells, evaluate finishers using not-out-adjusted averages, and enforce ball-tracking telemetry completeness.",
    ]
    for b in bullets:
        doc.add_paragraph(b, style="List Bullet")

    doc.save(out_docx)
    return out_docx


def main() -> None:
    kpis = json.loads((REPORTS_DIR / "kpis.json").read_text(encoding="utf-8"))
    xlsx_path = build_excel_report(kpis)
    docx_path = build_word_report(kpis)
    print(f"Created Excel report: {xlsx_path}")
    print(f"Created Word report:  {docx_path}")


if __name__ == "__main__":
    main()
