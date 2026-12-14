"""Interactive Streamlit Dashboard for IPL / Cricket Player Performance.

Run with:
    streamlit run app/streamlit_app.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent
CLEAN_DIR = BASE_DIR / "data" / "clean"

st.set_page_config(
    page_title="IPL Player Performance Dashboard",
    page_icon="🏏",
    layout="wide",
)


@st.cache_data
def load_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    bat = pd.read_csv(CLEAN_DIR / "fact_batting_innings.csv")
    bwl = pd.read_csv(CLEAN_DIR / "fact_bowling_innings.csv")
    players = pd.read_csv(CLEAN_DIR / "dim_players.csv", keep_default_na=False)
    teams = pd.read_csv(CLEAN_DIR / "dim_teams.csv")
    matches = pd.read_csv(CLEAN_DIR / "dim_matches.csv")
    return bat, bwl, players, teams, matches


def main() -> None:
    bat, bwl, players, teams, matches = load_data()

    st.title("🏏 IPL & Cricket Player Performance Dashboard")
    st.caption(
        "Data Source: Synthetic Agent-Generated IPL Dataset — "
        "`data/clean/fact_batting_innings.csv` & `data/clean/fact_bowling_innings.csv`"
    )

    # Sidebar filters
    st.sidebar.header("Dashboard Filters")
    seasons = sorted(bat["season_year"].unique().tolist())
    selected_seasons = st.sidebar.multiselect("Season", seasons, default=seasons)

    team_options = sorted(teams["team_name"].tolist())
    selected_teams = st.sidebar.multiselect("Team", team_options, default=team_options)

    role_options = sorted(players["role"].unique().tolist())
    selected_roles = st.sidebar.multiselect("Player Role", role_options, default=role_options)

    # Apply filters
    team_ids = teams[teams["team_name"].isin(selected_teams)]["team_id"].tolist()
    filtered_players = players[
        players["team_id"].isin(team_ids) & players["role"].isin(selected_roles)
    ]
    allowed_pids = filtered_players["player_id"].tolist()

    bat_f = bat[
        bat["season_year"].isin(selected_seasons)
        & bat["player_id"].isin(allowed_pids)
    ].merge(players[["player_id", "player_name", "role"]], on="player_id").merge(
        teams[["team_id", "team_code", "team_name"]], on="team_id"
    ).merge(
        matches[["match_id", "match_date"]], on="match_id"
    )

    bwl_f = bwl[
        bwl["season_year"].isin(selected_seasons)
        & bwl["player_id"].isin(allowed_pids)
    ].merge(players[["player_id", "player_name", "role"]], on="player_id").merge(
        teams[["team_id", "team_code", "team_name"]], on="team_id"
    )

    # 4 KPI Tiles
    total_runs = int(bat_f["runs_scored"].sum())
    dismissals = int((bat_f["not_out"] == 0).sum())
    bat_avg = round(total_runs / dismissals, 2) if dismissals > 0 else 0.0

    obs_bat = bat_f[bat_f["balls_faced"].notna() & (bat_f["balls_faced"] > 0)]
    strike_rate = (
        round(obs_bat["runs_scored"].sum() * 100.0 / obs_bat["balls_faced"].sum(), 2)
        if len(obs_bat) > 0
        else 0.0
    )
    total_wickets = int(bwl_f["wickets_taken"].sum())

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Runs", f"{total_runs:,}")
    c2.metric("Batting Average (Not-Out Adj.)", f"{bat_avg:.2f}")
    c3.metric("Strike Rate (Observed Balls)", f"{strike_rate:.2f}")
    c4.metric("Total Wickets", f"{total_wickets:,}")

    st.divider()

    if bat_f.empty:
        st.warning("No batting records match the selected filters.")
        return

    # 3 Charts
    col_a, col_b = st.columns(2)

    with col_a:
        st.subheader("1. Monthly Runs Trend")
        bat_f["year_month"] = pd.to_datetime(bat_f["match_date"]).dt.to_period("M").astype(str)
        monthly = bat_f.groupby("year_month", as_index=False)["runs_scored"].sum().sort_values("year_month")
        fig1, ax1 = plt.subplots(figsize=(6.5, 3.8))
        ax1.plot(monthly["year_month"], monthly["runs_scored"], marker="o", color="#1f4e78", linewidth=2)
        ax1.set_xlabel("Month")
        ax1.set_ylabel("Runs")
        ax1.tick_params(axis="x", rotation=30)
        ax1.grid(axis="y", linestyle="--", alpha=0.3)
        plt.tight_layout()
        st.pyplot(fig1)

    with col_b:
        st.subheader("2. Top 10 Run Scorers (Filtered)")
        top10 = (
            bat_f.groupby("player_name", as_index=False)["runs_scored"]
            .sum()
            .sort_values("runs_scored", ascending=True)
            .tail(10)
        )
        fig2, ax2 = plt.subplots(figsize=(6.5, 3.8))
        ax2.barh(top10["player_name"], top10["runs_scored"], color="#2a9d8f")
        ax2.set_xlabel("Runs Scored")
        ax2.grid(axis="x", linestyle="--", alpha=0.3)
        plt.tight_layout()
        st.pyplot(fig2)

    st.subheader("3. Runs Breakdown by Role Category")
    role_df = (
        bat_f.groupby("role", as_index=False)
        .agg(total_runs=("runs_scored", "sum"), boundary_runs=("boundary_runs", "sum"))
        .sort_values("total_runs", ascending=False)
    )
    fig3, ax3 = plt.subplots(figsize=(9, 3.4))
    x = range(len(role_df))
    ax3.bar(x, role_df["total_runs"], width=0.45, color="#264653", label="Total Runs")
    ax3.bar(x, role_df["boundary_runs"], width=0.45, color="#e9c46a", label="Boundary Runs")
    ax3.set_xticks(list(x))
    ax3.set_xticklabels(role_df["role"])
    ax3.set_ylabel("Runs")
    ax3.legend()
    ax3.grid(axis="y", linestyle="--", alpha=0.3)
    plt.tight_layout()
    st.pyplot(fig3)

    # Player Comparison Section
    st.divider()
    st.subheader("Player Comparison Card")
    player_list = sorted(filtered_players["player_name"].tolist())
    if len(player_list) >= 2:
        p_col1, p_col2 = st.columns(2)
        p1 = p_col1.selectbox("Select Player A", player_list, index=0)
        p2 = p_col2.selectbox("Select Player B", player_list, index=min(1, len(player_list) - 1))

        comp_rows = []
        for pname in [p1, p2]:
            p_bat = bat_f[bat_f["player_name"] == pname]
            p_bwl = bwl_f[bwl_f["player_name"] == pname]
            runs = int(p_bat["runs_scored"].sum())
            dism = int((p_bat["not_out"] == 0).sum())
            obs = p_bat[p_bat["balls_faced"].notna() & (p_bat["balls_faced"] > 0)]
            sr = round(obs["runs_scored"].sum() * 100.0 / obs["balls_faced"].sum(), 2) if len(obs) else 0.0
            comp_rows.append(
                {
                    "Player": pname,
                    "Innings": len(p_bat),
                    "Not Outs": int(p_bat["not_out"].sum()),
                    "Runs": runs,
                    "Highest": int(p_bat["runs_scored"].max()) if len(p_bat) else 0,
                    "Batting Avg": round(runs / dism, 2) if dism > 0 else float(runs),
                    "Strike Rate": sr,
                    "4s / 6s": f"{int(p_bat['fours'].sum())} / {int(p_bat['sixes'].sum())}",
                    "Wickets": int(p_bwl["wickets_taken"].sum()),
                }
            )
        st.dataframe(pd.DataFrame(comp_rows), use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()
