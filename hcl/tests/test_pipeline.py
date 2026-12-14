"""Automated verification test suite for the IPL Cricket Performance pipeline (P15).

Checks:
1. No duplicate primary or natural keys
2. No missing required fields
3. Valid value ranges across dimensions and facts
4. Referential integrity (every fact row matches valid dimension rows)
5. Python total equals SQL total (league totals + 5 sample benchmark players)
6. Data quality log presence and non-empty audit counts

Prints PASS/FAIL per test case and writes reports/test_results.csv.
"""

from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
CLEAN_DIR = BASE_DIR / "data" / "clean"
DB_PATH = BASE_DIR / "data" / "ipl_cricket.db"
REPORTS_DIR = BASE_DIR / "reports"


def run_all_tests() -> list[dict]:
    teams = pd.read_csv(CLEAN_DIR / "dim_teams.csv")
    players = pd.read_csv(CLEAN_DIR / "dim_players.csv", keep_default_na=False)
    matches = pd.read_csv(CLEAN_DIR / "dim_matches.csv")
    dates = pd.read_csv(CLEAN_DIR / "dim_date.csv")
    bat = pd.read_csv(CLEAN_DIR / "fact_batting_innings.csv")
    bwl = pd.read_csv(CLEAN_DIR / "fact_bowling_innings.csv")
    dq_log = pd.read_csv(CLEAN_DIR / "data_quality_log.csv")
    kpis = json.loads((REPORTS_DIR / "kpis.json").read_text(encoding="utf-8"))
    sql_5 = pd.read_csv(REPORTS_DIR / "sql_results" / "q7_sample_5_players_verification.csv")

    results: list[dict] = []

    def record(test_name: str, passed: bool, details: str) -> None:
        status = "PASS" if passed else "FAIL"
        results.append({"test_case": test_name, "status": status, "details": details})
        print(f"[{status}] {test_name}: {details}")

    # 1. No duplicate primary keys or natural keys
    pk_checks = [
        ("dim_teams.team_id", teams["team_id"].is_unique),
        ("dim_players.player_id", players["player_id"].is_unique),
        ("dim_matches.match_id", matches["match_id"].is_unique),
        ("dim_date.date_key", dates["date_key"].is_unique),
        ("fact_batting_innings.batting_id", bat["batting_id"].is_unique),
        ("fact_bowling_innings.bowling_id", bwl["bowling_id"].is_unique),
        (
            "fact_batting_innings.(match_id,player_id,innings_no)",
            not bat.duplicated(subset=["match_id", "player_id", "innings_no"]).any(),
        ),
        (
            "fact_bowling_innings.(match_id,player_id,innings_no)",
            not bwl.duplicated(subset=["match_id", "player_id", "innings_no"]).any(),
        ),
    ]
    failed_pks = [name for name, ok in pk_checks if not ok]
    record(
        "no_duplicate_keys",
        len(failed_pks) == 0,
        "All PKs & natural keys unique" if not failed_pks else f"Duplicates in: {failed_pks}",
    )

    # 2. No missing required fields
    req_bat_cols = [
        "batting_id", "match_id", "season_year", "player_id", "team_id",
        "opponent_team_id", "innings_no", "batting_position", "runs_scored",
        "fours", "sixes", "not_out", "dismissal_type", "balls_data_missing_flag",
    ]
    req_bwl_cols = [
        "bowling_id", "match_id", "season_year", "player_id", "team_id",
        "opponent_team_id", "innings_no", "overs_bowled", "balls_bowled",
        "runs_conceded", "wickets_taken", "economy_rate",
    ]
    missing_bat = int(bat[req_bat_cols].isna().sum().sum())
    missing_bwl = int(bwl[req_bwl_cols].isna().sum().sum())
    missing_flag_ok = bool((bat["balls_faced"].isna() == (bat["balls_data_missing_flag"] == 1)).all())
    record(
        "no_missing_required_fields",
        (missing_bat == 0 and missing_bwl == 0 and missing_flag_ok),
        f"Missing required cells: bat={missing_bat}, bwl={missing_bwl}, missing_flag_consistent={missing_flag_ok}",
    )

    # 3. Valid value ranges
    valid_ranges = (
        (bat["runs_scored"] >= 0).all()
        and (bat["fours"] >= 0).all()
        and (bat["sixes"] >= 0).all()
        and bat["not_out"].isin([0, 1]).all()
        and bat["batting_position"].between(1, 11).all()
        and (bwl["overs_bowled"] > 0).all()
        and (bwl["balls_bowled"] > 0).all()
        and (bwl["runs_conceded"] >= 0).all()
        and bwl["wickets_taken"].between(0, 10).all()
        and players["age"].between(15, 55).all()
    )
    record(
        "valid_value_ranges",
        bool(valid_ranges),
        "All numeric & domain ranges verified across players, batting, and bowling tables",
    )

    # 4. Referential integrity (every fact row has matching dimension row)
    fk_checks = [
        bat["match_id"].isin(matches["match_id"]).all(),
        bat["player_id"].isin(players["player_id"]).all(),
        bat["team_id"].isin(teams["team_id"]).all(),
        bat["opponent_team_id"].isin(teams["team_id"]).all(),
        bwl["match_id"].isin(matches["match_id"]).all(),
        bwl["player_id"].isin(players["player_id"]).all(),
        bwl["team_id"].isin(teams["team_id"]).all(),
        bwl["opponent_team_id"].isin(teams["team_id"]).all(),
        matches["match_date"].isin(dates["date_key"]).all(),
    ]
    record(
        "referential_integrity_fact_to_dim",
        all(bool(c) for c in fk_checks),
        "All 9 fact-to-dimension and match-to-date foreign keys resolved 100%",
    )

    # 5. Python total equals SQL total (league level)
    conn = sqlite3.connect(DB_PATH)
    sql_tot = pd.read_sql_query(
        """
        SELECT
            SUM(runs_scored) AS total_runs,
            SUM(not_out) AS total_not_outs,
            COUNT(*) AS bat_rows
        FROM fact_batting_innings
        """,
        conn,
    ).iloc[0]
    sql_bwl = pd.read_sql_query(
        "SELECT SUM(wickets_taken) AS total_wickets, COUNT(*) AS bwl_rows FROM fact_bowling_innings",
        conn,
    ).iloc[0]
    conn.close()

    py_runs = int(bat["runs_scored"].sum())
    py_not_outs = int(bat["not_out"].sum())
    py_wickets = int(bwl["wickets_taken"].sum())
    league_match = (
        py_runs == int(sql_tot["total_runs"]) == int(kpis["overall_kpis"]["total_runs_scored"])
        and py_not_outs == int(sql_tot["total_not_outs"]) == int(kpis["overall_kpis"]["total_not_outs"])
        and py_wickets == int(sql_bwl["total_wickets"]) == int(kpis["overall_kpis"]["total_wickets_taken"])
    )
    record(
        "python_equals_sql_league_totals",
        league_match,
        f"Runs={py_runs}, NotOuts={py_not_outs}, Wickets={py_wickets} match across CSV, SQLite, and kpis.json",
    )

    # 6. Five sample players reconciliation (Python vs SQL)
    py_5_df = pd.DataFrame(kpis["sample_5_players_verification"]).sort_values("player_id").reset_index(drop=True)
    sql_5_df = sql_5.sort_values("player_id").reset_index(drop=True)
    five_match = (
        (py_5_df["player_id"] == sql_5_df["player_id"]).all()
        and (py_5_df["total_runs"] == sql_5_df["total_runs"]).all()
        and (py_5_df["batting_average"] == sql_5_df["batting_average"]).all()
        and (py_5_df["strike_rate"] == sql_5_df["strike_rate"]).all()
    )
    record(
        "sample_5_players_python_equals_sql",
        bool(five_match),
        f"Verified {len(py_5_df)} benchmark players: runs, batting_average, and strike_rate identical",
    )

    # 7. Data quality log audit check
    dq_ok = (
        list(dq_log.columns) == ["issue", "rule_applied", "rows_affected"]
        and len(dq_log) >= 10
        and (dq_log["rows_affected"] > 0).all()
    )
    record(
        "data_quality_log_complete",
        dq_ok,
        f"{len(dq_log)} cleaning rules logged, total rows affected={int(dq_log['rows_affected'].sum())}",
    )

    out_df = pd.DataFrame(results)
    out_df.to_csv(REPORTS_DIR / "test_results.csv", index=False)
    return results


def test_pipeline_all_pass() -> None:
    """Pytest entry point."""
    results = run_all_tests()
    failed = [r for r in results if r["status"] != "PASS"]
    assert not failed, f"Failed pipeline tests: {failed}"


if __name__ == "__main__":
    res = run_all_tests()
    failed_tests = [r for r in res if r["status"] != "PASS"]
    print(f"\nSaved test results to {REPORTS_DIR / 'test_results.csv'}")
    if failed_tests:
        sys.exit(1)
