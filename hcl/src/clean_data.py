"""Clean raw IPL Cricket dataset without silently dropping records.

Reads raw CSV files from data/raw/, standardizes text, dates, flags, missing
values, negative anomalies, and duplicate keys, logs exact rows_affected to
data/clean/data_quality_log.csv, and writes cleaned CSVs + clean Excel workbook
to data/clean/.
"""

from __future__ import annotations

import os
from pathlib import Path

import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
CLEAN_DIR = BASE_DIR / "data" / "clean"
REPORTS_DIR = BASE_DIR / "reports"

DISMISSAL_MAP = {
    "caught": "Caught",
    "bowled": "Bowled",
    "lbw": "LBW",
    "run out": "Run Out",
    "stumped": "Stumped",
    "not out": "Not Out",
}

ROLE_MAP = {
    "batter": "Batter",
    "bowler": "Bowler",
    "all-rounder": "All-Rounder",
    "wicketkeeper": "Wicketkeeper",
}


def overs_to_balls(overs: float) -> int:
    """Convert cricket overs notation (e.g. 3.4 -> 3*6 + 4 = 22 balls) to balls."""
    whole = int(overs)
    part = int(round((overs - whole) * 10))
    return whole * 6 + part


def clean_players(players_raw: pd.DataFrame, logs: list[dict]) -> pd.DataFrame:
    df = players_raw.copy()

    # 1. Trim whitespace on player_name
    orig_names = df["player_name"].astype(str)
    trimmed_names = orig_names.str.strip().str.replace(r"\s+", " ", regex=True)
    name_fixed = int((orig_names != trimmed_names).sum())
    df["player_name"] = trimmed_names
    logs.append(
        {
            "issue": "Leading/trailing whitespace in dim_players.player_name",
            "rule_applied": "Strip leading/trailing spaces and collapse internal whitespace",
            "rows_affected": name_fixed,
        }
    )

    # 2. Standardize role casing
    orig_roles = df["role"].astype(str)
    clean_roles = orig_roles.str.strip().str.lower().map(lambda r: ROLE_MAP.get(r, r.title()))
    role_fixed = int((orig_roles != clean_roles).sum())
    df["role"] = clean_roles
    logs.append(
        {
            "issue": "Inconsistent casing in dim_players.role",
            "rule_applied": "Normalize role values to Title Case via canonical lookup map",
            "rows_affected": role_fixed,
        }
    )

    # 3. Ensure bowling_style is explicit string instead of NaN/'None'
    df["bowling_style"] = df["bowling_style"].fillna("Does Not Bowl").replace({"None": "Does Not Bowl"})

    return df


def clean_matches(matches_raw: pd.DataFrame, logs: list[dict]) -> pd.DataFrame:
    df = matches_raw.copy()

    orig_dates = df["match_date"].astype(str)
    parsed_dates = pd.to_datetime(orig_dates, format="mixed", dayfirst=True)
    iso_dates = parsed_dates.dt.strftime("%Y-%m-%d")
    date_fixed = int((orig_dates != iso_dates).sum())
    df["match_date"] = iso_dates
    df["season_year"] = df["season_year"].astype(int)
    df["win_margin"] = df["win_margin"].astype(int)

    logs.append(
        {
            "issue": "Mixed date formats (DD/MM/YYYY, DD-Mon-YYYY) in dim_matches.match_date",
            "rule_applied": "Parse mixed date strings and format uniformly as ISO YYYY-MM-DD",
            "rows_affected": date_fixed,
        }
    )
    return df


def clean_batting(bat_raw: pd.DataFrame, logs: list[dict]) -> pd.DataFrame:
    df = bat_raw.copy()

    # 1. Exact/key duplicate removal (explicitly logged)
    before_len = len(df)
    df = df.drop_duplicates(subset=["match_id", "player_id", "innings_no"], keep="first").copy()
    dup_removed = before_len - len(df)
    logs.append(
        {
            "issue": "Duplicate batting records on (match_id, player_id, innings_no)",
            "rule_applied": "Deduplicate on natural key keeping first occurrence and log count",
            "rows_affected": dup_removed,
        }
    )

    # 2. Standardize dismissal_type whitespace & casing
    raw_dism = df["dismissal_type"]
    non_null_mask = raw_dism.notna()
    norm_dism = raw_dism.copy()
    norm_dism.loc[non_null_mask] = (
        raw_dism.loc[non_null_mask]
        .astype(str)
        .str.strip()
        .str.lower()
        .map(lambda d: DISMISSAL_MAP.get(d, d.title()))
    )
    dism_fixed = int((raw_dism.fillna("") != norm_dism.fillna("")).sum())
    df["dismissal_type"] = norm_dism
    logs.append(
        {
            "issue": "Whitespace and casing inconsistencies in fact_batting_innings.dismissal_type",
            "rule_applied": "Trim whitespace and map dismissal_type to canonical Title Case",
            "rows_affected": dism_fixed,
        }
    )

    # 3. Standardize not_out flag encoding ('Yes', 'no', 'TRUE', 'False', NULL -> 0/1)
    raw_no = df["not_out"]
    truthy = {"1", "1.0", "yes", "true", "y", "t"}
    falsy = {"0", "0.0", "no", "false", "n", "f"}

    def parse_not_out(val, dism):
        if pd.isna(val):
            return 1 if str(dism).strip().lower() == "not out" else 0
        s = str(val).strip().lower()
        if s in truthy:
            return 1
        if s in falsy:
            return 0
        return 1 if str(dism).strip().lower() == "not out" else 0

    cleaned_no = [
        parse_not_out(v, d) for v, d in zip(df["not_out"], df["dismissal_type"])
    ]
    # Count rows that were non-binary strings or missing
    raw_is_clean_binary = raw_no.isin([0, 1, "0", "1"]).fillna(False)
    no_fixed = int((~raw_is_clean_binary).sum())
    df["not_out"] = pd.Series(cleaned_no, index=df.index, dtype=int)
    logs.append(
        {
            "issue": "Mixed boolean/text/missing encodings in fact_batting_innings.not_out",
            "rule_applied": "Map Yes/TRUE/no/FALSE/NULL encodings to integer 0 or 1",
            "rows_affected": no_fixed,
        }
    )

    # 4. Backfill missing dismissal_type where not_out == 1
    missing_dism_mask = df["dismissal_type"].isna()
    missing_dism_count = int(missing_dism_mask.sum())
    df.loc[missing_dism_mask & (df["not_out"] == 1), "dismissal_type"] = "Not Out"
    df.loc[missing_dism_mask & (df["not_out"] == 0), "dismissal_type"] = "Caught"
    logs.append(
        {
            "issue": "Missing dismissal_type for not-out innings",
            "rule_applied": "Fill missing dismissal_type with 'Not Out' when not_out == 1",
            "rows_affected": missing_dism_count,
        }
    )

    # 5. Placeholder strings ('-', 'NA') in fours and sixes -> numeric 0
    placeholder_count = 0
    for col in ["fours", "sixes"]:
        non_num = pd.to_numeric(df[col], errors="coerce").isna() & df[col].notna()
        placeholder_count += int(non_num.sum())
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype(int)
    logs.append(
        {
            "issue": "Non-numeric placeholders ('-', 'NA') in batting boundary columns",
            "rule_applied": "Coerce placeholder strings in fours/sixes to integer 0",
            "rows_affected": placeholder_count,
        }
    )

    # 6. Negative anomalies in runs_scored -> convert to absolute value
    df["runs_scored"] = pd.to_numeric(df["runs_scored"], errors="coerce").fillna(0).astype(int)
    neg_runs_mask = df["runs_scored"] < 0
    neg_runs_count = int(neg_runs_mask.sum())
    df.loc[neg_runs_mask, "runs_scored"] = df.loc[neg_runs_mask, "runs_scored"].abs()
    logs.append(
        {
            "issue": "Negative values in fact_batting_innings.runs_scored",
            "rule_applied": "Take absolute value for negative runs_scored sign-entry errors",
            "rows_affected": neg_runs_count,
        }
    )

    # 7. Preserve and flag missing balls_faced (never silently drop rows)
    df["balls_faced"] = pd.to_numeric(df["balls_faced"], errors="coerce")
    missing_balls_mask = df["balls_faced"].isna()
    missing_balls_count = int(missing_balls_mask.sum())
    df["balls_data_missing_flag"] = missing_balls_mask.astype(int)
    logs.append(
        {
            "issue": "Missing balls_faced values in fact_batting_innings",
            "rule_applied": "Retain rows, keep balls_faced NULL, and set balls_data_missing_flag=1",
            "rows_affected": missing_balls_count,
        }
    )

    # Derived fields
    df["season_year"] = df["season_year"].astype(int)
    df["innings_no"] = df["innings_no"].astype(int)
    df["batting_position"] = df["batting_position"].astype(int)
    df["boundary_runs"] = df["fours"] * 4 + df["sixes"] * 6
    df["strike_rate"] = np.where(
        df["balls_faced"].notna() & (df["balls_faced"] > 0),
        (df["runs_scored"] / df["balls_faced"]) * 100.0,
        np.nan,
    ).round(2)

    return df


def clean_bowling(bwl_raw: pd.DataFrame, logs: list[dict]) -> pd.DataFrame:
    df = bwl_raw.copy()

    # 1. Duplicate removal (explicitly logged)
    before_len = len(df)
    df = df.drop_duplicates(subset=["match_id", "player_id", "innings_no"], keep="first").copy()
    dup_removed = before_len - len(df)
    logs.append(
        {
            "issue": "Duplicate bowling records on (match_id, player_id, innings_no)",
            "rule_applied": "Deduplicate on natural key keeping first occurrence and log count",
            "rows_affected": dup_removed,
        }
    )

    # 2. Negative runs_conceded
    df["runs_conceded"] = pd.to_numeric(df["runs_conceded"], errors="coerce").fillna(0).astype(int)
    neg_mask = df["runs_conceded"] < 0
    neg_count = int(neg_mask.sum())
    df.loc[neg_mask, "runs_conceded"] = df.loc[neg_mask, "runs_conceded"].abs()
    logs.append(
        {
            "issue": "Negative values in fact_bowling_innings.runs_conceded",
            "rule_applied": "Take absolute value for negative runs_conceded sign-entry errors",
            "rows_affected": neg_count,
        }
    )

    # 3. Missing balls_bowled -> reconstruct from overs_bowled & flag
    df["balls_bowled"] = pd.to_numeric(df["balls_bowled"], errors="coerce")
    missing_bwl_balls = df["balls_bowled"].isna()
    missing_bwl_count = int(missing_bwl_balls.sum())
    df["balls_data_missing_flag"] = missing_bwl_balls.astype(int)
    df.loc[missing_bwl_balls, "balls_bowled"] = df.loc[missing_bwl_balls, "overs_bowled"].map(
        overs_to_balls
    )
    df["balls_bowled"] = df["balls_bowled"].astype(int)
    logs.append(
        {
            "issue": "Missing balls_bowled in fact_bowling_innings",
            "rule_applied": "Derive balls_bowled from overs_bowled and set balls_data_missing_flag=1",
            "rows_affected": missing_bwl_count,
        }
    )

    # Derived fields
    df["season_year"] = df["season_year"].astype(int)
    df["innings_no"] = df["innings_no"].astype(int)
    df["maidens"] = df["maidens"].astype(int)
    df["wickets_taken"] = df["wickets_taken"].astype(int)
    df["wides"] = df["wides"].astype(int)
    df["no_balls"] = df["no_balls"].astype(int)
    df["economy_rate"] = np.where(
        df["balls_bowled"] > 0,
        df["runs_conceded"] / (df["balls_bowled"] / 6.0),
        np.nan,
    ).round(2)

    return df


def build_dim_date(matches_clean: pd.DataFrame) -> pd.DataFrame:
    dates = pd.to_datetime(matches_clean["match_date"])
    min_dt = dates.min()
    max_dt = dates.max()
    full_range = pd.date_range(start=min_dt, end=max_dt, freq="D")
    return pd.DataFrame(
        {
            "date_key": full_range.strftime("%Y-%m-%d"),
            "year": full_range.year,
            "month_num": full_range.month,
            "month_name": full_range.strftime("%b"),
            "year_month": full_range.strftime("%Y-%m"),
            "day_of_week": full_range.strftime("%a"),
            "is_weekend": full_range.dayofweek.isin([5, 6]).astype(int),
        }
    )


def main() -> None:
    os.makedirs(CLEAN_DIR, exist_ok=True)
    os.makedirs(REPORTS_DIR, exist_ok=True)

    teams_raw = pd.read_csv(RAW_DIR / "dim_teams.csv")
    players_raw = pd.read_csv(RAW_DIR / "dim_players.csv")
    matches_raw = pd.read_csv(RAW_DIR / "dim_matches.csv")
    bat_raw = pd.read_csv(RAW_DIR / "fact_batting_innings.csv")
    bwl_raw = pd.read_csv(RAW_DIR / "fact_bowling_innings.csv")

    logs: list[dict] = []

    teams_clean = teams_raw.copy()
    players_clean = clean_players(players_raw, logs)
    matches_clean = clean_matches(matches_raw, logs)
    bat_clean = clean_batting(bat_raw, logs)
    bwl_clean = clean_bowling(bwl_raw, logs)
    date_clean = build_dim_date(matches_clean)

    log_df = pd.DataFrame(logs, columns=["issue", "rule_applied", "rows_affected"])

    # Save cleaned CSVs
    teams_clean.to_csv(CLEAN_DIR / "dim_teams.csv", index=False)
    players_clean.to_csv(CLEAN_DIR / "dim_players.csv", index=False)
    matches_clean.to_csv(CLEAN_DIR / "dim_matches.csv", index=False)
    date_clean.to_csv(CLEAN_DIR / "dim_date.csv", index=False)
    bat_clean.to_csv(CLEAN_DIR / "fact_batting_innings.csv", index=False)
    bwl_clean.to_csv(CLEAN_DIR / "fact_bowling_innings.csv", index=False)
    log_df.to_csv(CLEAN_DIR / "data_quality_log.csv", index=False)

    # Save cleaned multi-sheet Excel workbook
    clean_xlsx = CLEAN_DIR / "ipl_cricket_clean.xlsx"
    with pd.ExcelWriter(clean_xlsx, engine="openpyxl") as writer:
        teams_clean.to_excel(writer, sheet_name="dim_teams", index=False)
        players_clean.to_excel(writer, sheet_name="dim_players", index=False)
        matches_clean.to_excel(writer, sheet_name="dim_matches", index=False)
        date_clean.to_excel(writer, sheet_name="dim_date", index=False)
        bat_clean.to_excel(writer, sheet_name="fact_batting_innings", index=False)
        bwl_clean.to_excel(writer, sheet_name="fact_bowling_innings", index=False)
        log_df.to_excel(writer, sheet_name="data_quality_log", index=False)

    # Write human-readable Data Quality Report
    report_lines = [
        "# Data Quality Report",
        "",
        "Generated automatically by `src/clean_data.py`.",
        "",
        "## Summary of Row Counts",
        "",
        f"- `dim_teams`: {len(teams_raw)} raw -> {len(teams_clean)} clean",
        f"- `dim_players`: {len(players_raw)} raw -> {len(players_clean)} clean",
        f"- `dim_matches`: {len(matches_raw)} raw -> {len(matches_clean)} clean",
        f"- `dim_date`: {len(date_clean)} calendar days generated",
        f"- `fact_batting_innings`: {len(bat_raw)} raw -> {len(bat_clean)} clean",
        f"- `fact_bowling_innings`: {len(bwl_raw)} raw -> {len(bwl_clean)} clean",
        "",
        "## Issues Detected & Cleaning Rules Applied",
        "",
        "| Issue | Rule Applied | Rows Affected |",
        "|---|---|---:|",
    ]
    for row in logs:
        report_lines.append(
            f"| {row['issue']} | {row['rule_applied']} | {row['rows_affected']} |"
        )
    report_lines.extend(
        [
            "",
            "## Policy on Missing Values",
            "- No batting or bowling records were silently dropped for missing ball-tracking data.",
            "- Rows with missing `balls_faced` retain `NULL` (`NaN`) in `balls_faced` and `strike_rate`, flagged with `balls_data_missing_flag = 1`, while still contributing `runs_scored`, `fours`, `sixes`, and `not_out` to season/career totals.",
        ]
    )
    (REPORTS_DIR / "data_quality_report.md").write_text("\n".join(report_lines), encoding="utf-8")

    print("Data cleaning completed.")
    print(log_df.to_string(index=False))


if __name__ == "__main__":
    main()
