"""Compute cricket performance KPIs and generate 4 analytical PNG charts.

Outputs:
- reports/kpis.json
- reports/charts/01_monthly_runs_trend.png
- reports/charts/02_team_city_performance.png
- reports/charts/03_runs_by_player_role_category.png
- reports/charts/04_problem_area_bowling_economy_and_missing_balls.png
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
CLEAN_DIR = BASE_DIR / "data" / "clean"
REPORTS_DIR = BASE_DIR / "reports"
CHARTS_DIR = REPORTS_DIR / "charts"


def compute_kpis(
    players: pd.DataFrame,
    teams: pd.DataFrame,
    matches: pd.DataFrame,
    bat: pd.DataFrame,
    bwl: pd.DataFrame,
) -> dict:
    # Assumption 1: Batting average = total_runs / dismissals (innings where not_out == 0).
    # Assumption 2: Strike rate excludes innings where balls_faced is NULL (missing tracking data)
    #               so numerator and denominator stay aligned on observed-balls innings.
    total_runs = int(bat["runs_scored"].sum())
    total_innings = int(len(bat))
    total_not_outs = int(bat["not_out"].sum())
    total_dismissals = int((bat["not_out"] == 0).sum())
    overall_bat_avg = round(total_runs / total_dismissals, 2) if total_dismissals > 0 else 0.0

    obs_bat = bat[bat["balls_faced"].notna() & (bat["balls_faced"] > 0)]
    overall_sr = round(
        float(obs_bat["runs_scored"].sum()) * 100.0 / float(obs_bat["balls_faced"].sum()),
        2,
    )

    total_wickets = int(bwl["wickets_taken"].sum())
    total_runs_conceded = int(bwl["runs_conceded"].sum())
    total_balls_bowled = int(bwl["balls_bowled"].sum())
    overall_econ = round(total_runs_conceded / (total_balls_bowled / 6.0), 2)

    # Top batter & top bowler overall
    bat_player = (
        bat.merge(players[["player_id", "player_name"]], on="player_id")
        .groupby(["player_id", "player_name"], as_index=False)
        .agg(
            runs=("runs_scored", "sum"),
            dismissals=("not_out", lambda s: int((s == 0).sum())),
            innings=("batting_id", "count"),
            not_outs=("not_out", "sum"),
            fours=("fours", "sum"),
            sixes=("sixes", "sum"),
        )
    )
    # Observed-balls strike rate per player
    obs_player_sr = (
        obs_bat.groupby("player_id", as_index=False)
        .agg(obs_runs=("runs_scored", "sum"), obs_balls=("balls_faced", "sum"))
    )
    bat_player = bat_player.merge(obs_player_sr, on="player_id", how="left")
    bat_player["batting_average"] = (bat_player["runs"] / bat_player["dismissals"].replace(0, pd.NA)).round(2)
    bat_player["strike_rate"] = ((bat_player["obs_runs"] * 100.0) / bat_player["obs_balls"]).round(2)
    bat_player = bat_player.sort_values(["runs", "batting_average"], ascending=[False, False])

    top_batter = bat_player.iloc[0]

    bwl_player = (
        bwl.merge(players[["player_id", "player_name"]], on="player_id")
        .groupby(["player_id", "player_name"], as_index=False)
        .agg(
            wickets=("wickets_taken", "sum"),
            runs_conceded=("runs_conceded", "sum"),
            balls_bowled=("balls_bowled", "sum"),
        )
    )
    bwl_player["economy_rate"] = (bwl_player["runs_conceded"] / (bwl_player["balls_bowled"] / 6.0)).round(2)
    bwl_player = bwl_player.sort_values(["wickets", "economy_rate"], ascending=[False, True])
    top_bowler = bwl_player.iloc[0]

    # Sample 5 players verification dictionary
    sample_ids = ["PL001", "PL003", "PL006", "PL011", "PL026"]
    sample_5 = bat_player[bat_player["player_id"].isin(sample_ids)].copy()
    sample_5_records = []
    for _, r in sample_5.iterrows():
        sample_5_records.append(
            {
                "player_id": r["player_id"],
                "player_name": r["player_name"],
                "innings": int(r["innings"]),
                "not_outs": int(r["not_outs"]),
                "dismissals": int(r["dismissals"]),
                "total_runs": int(r["runs"]),
                "total_balls_known": int(r["obs_balls"]),
                "total_fours": int(r["fours"]),
                "total_sixes": int(r["sixes"]),
                "batting_average": float(r["batting_average"]),
                "strike_rate": float(r["strike_rate"]),
            }
        )

    # Season summary
    season_runs = (
        bat.groupby("season_year", as_index=False)["runs_scored"]
        .sum()
        .to_dict("records")
    )

    return {
        "dataset_summary": {
            "total_matches": int(len(matches)),
            "total_players": int(len(players)),
            "total_teams": int(len(teams)),
            "total_batting_innings": total_innings,
            "total_bowling_innings": int(len(bwl)),
            "seasons_covered": sorted(matches["season_year"].unique().tolist()),
        },
        "overall_kpis": {
            "total_runs_scored": total_runs,
            "total_not_outs": total_not_outs,
            "overall_batting_average": overall_bat_avg,
            "overall_strike_rate": overall_sr,
            "total_fours": int(bat["fours"].sum()),
            "total_sixes": int(bat["sixes"].sum()),
            "total_wickets_taken": total_wickets,
            "overall_bowling_economy": overall_econ,
            "missing_balls_faced_innings": int(bat["balls_data_missing_flag"].sum()),
            "reconstructed_balls_bowled_innings": int(bwl["balls_data_missing_flag"].sum()),
        },
        "top_performers": {
            "top_batter": {
                "player_id": top_batter["player_id"],
                "player_name": top_batter["player_name"],
                "total_runs": int(top_batter["runs"]),
                "batting_average": float(top_batter["batting_average"]),
                "strike_rate": float(top_batter["strike_rate"]),
            },
            "top_bowler": {
                "player_id": top_bowler["player_id"],
                "player_name": top_bowler["player_name"],
                "total_wickets": int(top_bowler["wickets"]),
                "economy_rate": float(top_bowler["economy_rate"]),
            },
        },
        "season_runs": season_runs,
        "sample_5_players_verification": sample_5_records,
    }


def make_charts(
    players: pd.DataFrame,
    teams: pd.DataFrame,
    matches: pd.DataFrame,
    bat: pd.DataFrame,
    bwl: pd.DataFrame,
) -> None:
    plt.rcParams.update({"figure.dpi": 130, "axes.spines.top": False, "axes.spines.right": False})

    # Chart 1: Monthly Scoring Trend across Seasons
    bat_dates = bat.merge(matches[["match_id", "match_date"]], on="match_id")
    bat_dates["year_month"] = pd.to_datetime(bat_dates["match_date"]).dt.to_period("M").astype(str)
    monthly = (
        bat_dates.groupby("year_month", as_index=False)
        .agg(total_runs=("runs_scored", "sum"), avg_runs_per_innings=("runs_scored", "mean"))
        .sort_values("year_month")
    )

    fig, ax1 = plt.subplots(figsize=(9, 4.8))
    ax1.plot(monthly["year_month"], monthly["total_runs"], marker="o", linewidth=2.4, color="#1f4e78", label="Total Runs")
    ax1.set_title("Monthly Batting Runs Trend Across IPL Seasons (2022-2024)", fontsize=12, fontweight="bold", pad=12)
    ax1.set_xlabel("Tournament Month (YYYY-MM)")
    ax1.set_ylabel("Total Runs Scored", color="#1f4e78")
    ax1.tick_params(axis="x", rotation=30)
    ax1.grid(axis="y", linestyle="--", alpha=0.35)
    for x, y in zip(monthly["year_month"], monthly["total_runs"]):
        ax1.annotate(f"{int(y):,}", (x, y), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=8)
    plt.tight_layout()
    fig.savefig(CHARTS_DIR / "01_monthly_runs_trend.png")
    plt.close(fig)

    # Chart 2: By Franchise City / Region (Total Runs & Win %)
    team_bat = (
        bat.merge(teams[["team_id", "home_city", "team_code"]], on="team_id")
        .groupby(["team_code", "home_city"], as_index=False)["runs_scored"]
        .sum()
        .sort_values("runs_scored", ascending=True)
    )
    fig, ax = plt.subplots(figsize=(9, 5.0))
    bars = ax.barh(
        team_bat["home_city"] + " (" + team_bat["team_code"] + ")",
        team_bat["runs_scored"],
        color="#2a9d8f",
    )
    ax.set_title("Total Batting Runs by Franchise City / Region (2022-2024)", fontsize=12, fontweight="bold", pad=12)
    ax.set_xlabel("Total Runs Scored")
    ax.set_ylabel("Franchise Home City (Team)")
    ax.grid(axis="x", linestyle="--", alpha=0.35)
    for bar in bars:
        w = bar.get_width()
        ax.text(w + 35, bar.get_y() + bar.get_height() / 2, f"{int(w):,}", va="center", fontsize=8.5)
    ax.set_xlim(0, team_bat["runs_scored"].max() * 1.13)
    plt.tight_layout()
    fig.savefig(CHARTS_DIR / "02_team_city_performance.png")
    plt.close(fig)

    # Chart 3: By Player Role Category (Runs Share & Strike Rate)
    role_agg = (
        bat.merge(players[["player_id", "role"]], on="player_id")
        .groupby("role", as_index=False)
        .agg(
            total_runs=("runs_scored", "sum"),
            boundary_runs=("boundary_runs", "sum"),
            innings=("batting_id", "count"),
        )
        .sort_values("total_runs", ascending=False)
    )
    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    x_pos = range(len(role_agg))
    ax.bar(x_pos, role_agg["total_runs"], width=0.52, color="#264653", label="Total Runs")
    ax.bar(x_pos, role_agg["boundary_runs"], width=0.52, color="#e9c46a", label="Boundary Runs (4s & 6s)")
    ax.set_xticks(list(x_pos))
    ax.set_xticklabels(role_agg["role"])
    ax.set_title("Total Runs vs Boundary Runs by Player Role Category", fontsize=12, fontweight="bold", pad=12)
    ax.set_xlabel("Player Role Category")
    ax.set_ylabel("Runs")
    ax.legend()
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    for idx, row in enumerate(role_agg.itertuples()):
        ax.text(idx, row.total_runs + 140, f"{int(row.total_runs):,}", ha="center", fontsize=9, fontweight="bold")
    ax.set_ylim(0, role_agg["total_runs"].max() * 1.15)
    plt.tight_layout()
    fig.savefig(CHARTS_DIR / "03_runs_by_player_role_category.png")
    plt.close(fig)

    # Chart 4: Problem Area — High-Economy Bowling Spells (>9.0 RPO) by Team
    bwl_team = bwl.merge(teams[["team_id", "team_code"]], on="team_id")
    bwl_team["is_expensive"] = (bwl_team["economy_rate"] > 9.0).astype(int)
    prob = (
        bwl_team.groupby("team_code", as_index=False)
        .agg(
            expensive_spells=("is_expensive", "sum"),
            total_spells=("bowling_id", "count"),
            avg_econ=("economy_rate", "mean"),
        )
    )
    prob["expensive_pct"] = (prob["expensive_spells"] * 100.0 / prob["total_spells"]).round(1)
    prob = prob.sort_values("expensive_pct", ascending=False)

    fig, ax = plt.subplots(figsize=(8.8, 4.8))
    colors = ["#e76f51" if v >= 45 else "#f4a261" for v in prob["expensive_pct"]]
    bars = ax.bar(prob["team_code"], prob["expensive_pct"], color=colors)
    ax.set_title("Problem Area: Share of Expensive Bowling Spells (>9.0 Economy) by Team", fontsize=12, fontweight="bold", pad=12)
    ax.set_xlabel("Team Code")
    ax.set_ylabel("Expensive Spells (% of Total Spells)")
    ax.axhline(prob["expensive_pct"].mean(), color="#264653", linestyle="--", linewidth=1.2, label=f"League Avg ({prob['expensive_pct'].mean():.1f}%)")
    ax.legend()
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    for bar in bars:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 1.0, f"{h:.1f}%", ha="center", fontsize=8.5)
    ax.set_ylim(0, prob["expensive_pct"].max() * 1.18)
    plt.tight_layout()
    fig.savefig(CHARTS_DIR / "04_problem_area_expensive_bowling_spells.png")
    plt.close(fig)


def main() -> None:
    os.makedirs(CHARTS_DIR, exist_ok=True)
    players = pd.read_csv(CLEAN_DIR / "dim_players.csv")
    teams = pd.read_csv(CLEAN_DIR / "dim_teams.csv")
    matches = pd.read_csv(CLEAN_DIR / "dim_matches.csv")
    bat = pd.read_csv(CLEAN_DIR / "fact_batting_innings.csv")
    bwl = pd.read_csv(CLEAN_DIR / "fact_bowling_innings.csv")

    kpis = compute_kpis(players, teams, matches, bat, bwl)
    kpis_path = REPORTS_DIR / "kpis.json"
    kpis_path.write_text(json.dumps(kpis, indent=2), encoding="utf-8")

    make_charts(players, teams, matches, bat, bwl)

    print(f"Saved KPIs to {kpis_path}")
    print(f"Saved 4 charts to {CHARTS_DIR}")
    print(json.dumps(kpis["overall_kpis"], indent=2))


if __name__ == "__main__":
    main()
