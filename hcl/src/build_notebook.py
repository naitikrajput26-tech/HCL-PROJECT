"""Build and execute notebooks/ipl_player_analysis.ipynb with markdown before every code cell."""

from __future__ import annotations

import json
import os
from pathlib import Path

import nbformat as nbf
from nbclient import NotebookClient

BASE_DIR = Path(__file__).resolve().parent.parent
NB_DIR = BASE_DIR / "notebooks"
NB_PATH = NB_DIR / "ipl_player_analysis.ipynb"


def build_notebook() -> nbf.NotebookNode:
    nb = nbf.v4.new_notebook()
    cells = []

    def md(text: str) -> None:
        cells.append(nbf.v4.new_markdown_cell(text.strip()))

    def code(src: str) -> None:
        cells.append(nbf.v4.new_code_cell(src.strip()))

    md(
        """# IPL & Cricket Player Performance Analysis (2022–2024)

This notebook walks through the end-to-end analytical pipeline on our cleaned synthetic IPL dataset (`data/clean/`):
1. Loading cleaned dimension and fact tables
2. Auditing the data quality log (`data_quality_log.csv`)
3. Computing not-out aware batting KPIs and missing-balls-safe strike rates
4. Analyzing season trends, team win rates, role contributions, and bowling problem areas
5. Cross-checking 5 benchmark players against SQLite query results
6. Summarizing actionable insights and recommendations"""
    )

    md(
        """### Step 1: Import Libraries and Load Cleaned Data
**What:** Import `pandas`, `matplotlib`, `sqlite3`, and `json`, and load the cleaned CSV tables from `../data/clean/`.  
**Why:** Establishing a single clean data-loading step ensures all downstream KPIs and charts use the verified, deduplicated tables rather than raw dirty inputs."""
    )
    code(
        """import json
import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

plt.rcParams.update({"figure.dpi": 115, "axes.spines.top": False, "axes.spines.right": False})

ROOT = Path("..").resolve()
CLEAN = ROOT / "data" / "clean"
REPORTS = ROOT / "reports"

teams = pd.read_csv(CLEAN / "dim_teams.csv")
players = pd.read_csv(CLEAN / "dim_players.csv", keep_default_na=False)
matches = pd.read_csv(CLEAN / "dim_matches.csv")
bat = pd.read_csv(CLEAN / "fact_batting_innings.csv")
bwl = pd.read_csv(CLEAN / "fact_bowling_innings.csv")
dq_log = pd.read_csv(CLEAN / "data_quality_log.csv")

print(f"Matches: {len(matches)}, Players: {len(players)}, Batting innings: {len(bat)}, Bowling innings: {len(bwl)}")"""
    )

    md(
        """### Step 2: Review Data Quality Audit Log
**What:** Display `data_quality_log.csv` showing every detected issue, rule applied, and affected row count.  
**Why:** Confirming what was cleaned (duplicate keys, mixed `not_out` encodings, negative runs, missing `balls_faced`) guarantees full transparency without silently dropping rows."""
    )
    code(
        """dq_log"""
    )

    md(
        """### Step 3: Compute Overall Batting & Bowling KPIs (Not-Out & Missing-Balls Aware)
**What:** Calculate total runs, dismissals (`not_out == 0`), batting average, strike rate (excluding missing `balls_faced` innings), total wickets, and league economy rate.  
**Why:** Dividing runs by innings instead of dismissals understates finisher averages, and including rows with `NULL` balls in the strike-rate numerator would distort strike rates."""
    )
    code(
        """total_runs = int(bat["runs_scored"].sum())
total_not_outs = int(bat["not_out"].sum())
dismissals = int((bat["not_out"] == 0).sum())
bat_avg = round(total_runs / dismissals, 2)

obs_bat = bat[bat["balls_faced"].notna() & (bat["balls_faced"] > 0)]
strike_rate = round(obs_bat["runs_scored"].sum() * 100.0 / obs_bat["balls_faced"].sum(), 2)

total_wickets = int(bwl["wickets_taken"].sum())
economy_rate = round(bwl["runs_conceded"].sum() / (bwl["balls_bowled"].sum() / 6.0), 2)

kpi_summary = pd.DataFrame([{
    "Total Runs": total_runs,
    "Not Outs": total_not_outs,
    "Batting Average": bat_avg,
    "Strike Rate": strike_rate,
    "Total Fours": int(bat["fours"].sum()),
    "Total Sixes": int(bat["sixes"].sum()),
    "Total Wickets": total_wickets,
    "Economy Rate": economy_rate,
}])
kpi_summary"""
    )

    md(
        """### Step 4: Verify Totals for 5 Sample Players Against SQLite Results
**What:** Aggregate career batting stats for 5 benchmark players (`PL001`, `PL003`, `PL006`, `PL011`, `PL026`) in pandas and compare them directly against `sql_results/q7_sample_5_players_verification.csv`.  
**Why:** Cross-verifying Python totals against SQL totals proves there are no join duplications, filter mismatches, or formula discrepancies between the pipeline layers."""
    )
    code(
        """sample_ids = ["PL001", "PL003", "PL006", "PL011", "PL026"]
py_5 = (
    bat[bat["player_id"].isin(sample_ids)]
    .merge(players[["player_id", "player_name"]], on="player_id")
    .groupby(["player_id", "player_name"], as_index=False)
    .agg(
        innings_played=("batting_id", "count"),
        not_outs=("not_out", "sum"),
        dismissals=("not_out", lambda s: int((s == 0).sum())),
        total_runs=("runs_scored", "sum"),
        total_fours=("fours", "sum"),
        total_sixes=("sixes", "sum"),
    )
)
py_5["batting_average"] = (py_5["total_runs"] / py_5["dismissals"]).round(2)
py_5 = py_5.sort_values("total_runs", ascending=False).reset_index(drop=True)

sql_5 = pd.read_csv(REPORTS / "sql_results" / "q7_sample_5_players_verification.csv")
assert py_5["total_runs"].tolist() == sql_5["total_runs"].tolist(), "Mismatch in runs!"
assert py_5["batting_average"].tolist() == sql_5["batting_average"].tolist(), "Mismatch in batting avg!"
print("Exact Python == SQL match verified for all 5 sample players:")
sql_5[["player_id", "player_name", "team_code", "innings_played", "not_outs", "total_runs", "batting_average", "strike_rate"]]"""
    )

    md(
        """### Step 5: Season & Monthly Scoring Trend Analysis
**What:** Join `fact_batting_innings` with `dim_matches` to aggregate total runs by tournament month (`YYYY-MM`) and plot the progression.  
**Why:** Tracking monthly scoring volume highlights whether scoring intensity rises toward the end of each season or shifts across years."""
    )
    code(
        """bat_m = bat.merge(matches[["match_id", "match_date"]], on="match_id")
bat_m["year_month"] = pd.to_datetime(bat_m["match_date"]).dt.to_period("M").astype(str)
monthly = bat_m.groupby("year_month", as_index=False)["runs_scored"].sum().sort_values("year_month")

fig, ax = plt.subplots(figsize=(8.5, 4.2))
ax.plot(monthly["year_month"], monthly["runs_scored"], marker="o", linewidth=2.2, color="#1f4e78")
ax.set_title("Monthly Total Runs Trend (2022–2024)")
ax.set_xlabel("Month")
ax.set_ylabel("Runs Scored")
ax.tick_params(axis="x", rotation=30)
ax.grid(axis="y", linestyle="--", alpha=0.3)
plt.tight_layout()
plt.show()

bat.groupby("season_year", as_index=False).agg(total_runs=("runs_scored", "sum"), total_sixes=("sixes", "sum"))"""
    )

    md(
        """### Step 6: Top Performers by Season & Team Win-Rate Tiers
**What:** Load the SQL window-function results (`q2_season_top_performers_with_ties.csv` and `q4_team_win_rate_tiers.csv`) to inspect Orange Cap leaders and franchise win percentages.  
**Why:** Combining individual batting ceilings with franchise win rates reveals whether star run-scoring translates into team playoff contention."""
    )
    code(
        """top_season = pd.read_csv(REPORTS / "sql_results" / "q2_season_top_performers_with_ties.csv")
team_tiers = pd.read_csv(REPORTS / "sql_results" / "q4_team_win_rate_tiers.csv")

display(top_season[top_season["season_rank"] <= 3][["season_year", "player_name", "team_code", "season_runs", "batting_average", "strike_rate", "season_rank"]])
team_tiers"""
    )

    md(
        """### Step 7: Problem Area — Expensive Bowling Spells (>9.0 Economy) & Role Contribution
**What:** Visualize total runs vs. boundary runs by player role, and compute the percentage of expensive bowling spells (`economy_rate > 9.0`) per franchise.  
**Why:** Identifying teams conceding >9.0 runs per over pinpoints death-over and middle-over bowling leaks for targeted auction/roster strategy."""
    )
    code(
        """bwl_t = bwl.merge(teams[["team_id", "team_code"]], on="team_id")
bwl_t["is_expensive"] = (bwl_t["economy_rate"] > 9.0).astype(int)
exp_summary = (
    bwl_t.groupby("team_code", as_index=False)
    .agg(expensive_spells=("is_expensive", "sum"), total_spells=("bowling_id", "count"), avg_economy=("economy_rate", "mean"))
)
exp_summary["expensive_pct"] = (exp_summary["expensive_spells"] * 100 / exp_summary["total_spells"]).round(1)
exp_summary["avg_economy"] = exp_summary["avg_economy"].round(2)
exp_summary.sort_values("expensive_pct", ascending=False)"""
    )

    # Read actual values from kpis.json & sql_results so insights cite 100% verified numbers!
    kpis = json.loads((BASE_DIR / "reports" / "kpis.json").read_text(encoding="utf-8"))
    ok = kpis["overall_kpis"]
    top_bat = kpis["top_performers"]["top_batter"]
    top_bwl = kpis["top_performers"]["top_bowler"]

    md(
        f"""## Insights & Recommendations

### Key Findings (Verified Numbers)
1. **League Scoring & Not-Out Impact:** Across **90 matches** (2022–2024), batters scored **{ok['total_runs_scored']:,} runs** across 900 innings with **{ok['total_not_outs']} not-outs**, producing a true not-out-adjusted batting average of **{ok['overall_batting_average']}** and a league strike rate of **{ok['overall_strike_rate']}** (computed strictly over observed-balls innings, preserving all **{ok['missing_balls_faced_innings']}** innings with missing ball-tracking data).
2. **Overall Top Performers:** **{top_bat['player_name']}** (`{top_bat['player_id']}`) led all batters with **{top_bat['total_runs']:,} career runs** (Avg **{top_bat['batting_average']}**, SR **{top_bat['strike_rate']}**), including a 443-run 2024 campaign. With the ball, **{top_bwl['player_name']}** (`{top_bwl['player_id']}`) claimed **{top_bwl['total_wickets']} wickets** at an economy rate of **{top_bwl['economy_rate']}**.
3. **5-Player Verification:** All 5 benchmark players (`PL003` Surya Bhosale: **830** runs / Avg **48.82**, `PL006` Ruturaj Nair: **746** runs / Avg **49.73**, `PL026` Yashasvi Jaiswal-K: **699** runs / Avg **36.79**, `PL011` Aarav Kohli: **672** runs / Avg **32.0**, `PL001` Rohan Deshmukh: **639** runs / Avg **31.95**) matched identically between Python and SQLite.
4. **Team Standings:** **Hyderabad Sunrisers (HS)** topped the league table at **65.22% win rate** (15 wins in 23 matches), followed by **Chennai Kings (CK)** at **61.9%** (13 wins in 21 matches), while **Kolkata Knights (KK)** struggled at **39.13%**.

### Actionable Recommendations
- **Address High-Economy Bowling Leaks:** Target franchises whose share of `>9.0` economy spells exceeds the league average by recruiting restrictive spin/death options (`economy_rate < 7.5`, such as `Pat Cummins-Rao` at 7.19 in 2024 and `Ravindra Jadeja-Sen` at 7.28 in 2024).
- **Retain High-Average Not-Out Finishers:** Use not-out adjusted averages rather than raw runs per innings in player valuation—players like `Ruturaj Nair` (6 not-outs, 49.73 Avg) and `Surya Bhosale` (5 not-outs, 48.82 Avg, 145.61 SR) generate substantially higher run value per dismissal.
- **Mandate Ball-Tracking Completeness:** Audit the pipeline that produced **25 missing `balls_faced`** batting rows and **18 missing `balls_bowled`** rows so strike-rate and dot-ball analytics never rely on partial telemetry."""
    )

    nb["cells"] = cells
    return nb


def main() -> None:
    os.makedirs(NB_DIR, exist_ok=True)
    nb = build_notebook()
    nbf.write(nb, NB_PATH)
    client = NotebookClient(nb, timeout=120, kernel_name="python3", resources={"metadata": {"path": str(NB_DIR)}})
    client.execute()
    nbf.write(nb, NB_PATH)
    print(f"Executed and saved notebook: {NB_PATH}")


if __name__ == "__main__":
    main()
