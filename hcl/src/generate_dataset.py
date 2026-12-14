"""Generate a synthetic, realistic IPL Cricket Player Performance raw dataset.

Creates both:
1. A multi-sheet Excel workbook: data/raw/ipl_cricket_raw.xlsx
2. Raw CSV files in data/raw/:
   - dim_teams.csv
   - dim_players.csv
   - dim_matches.csv
   - fact_batting_innings.csv
   - fact_bowling_innings.csv

Intentional data-quality issues are injected deterministically (seed=42) so the
cleaning pipeline can detect, fix, count, and log every anomaly without
silently dropping records.
"""

from __future__ import annotations

import os
import random
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"


def build_teams() -> pd.DataFrame:
    teams = [
        ("TM01", "Mumbai Titans", "MT", "Mumbai", "Wankhede Stadium", "Rohan Deshmukh"),
        ("TM02", "Chennai Kings", "CK", "Chennai", "M. A. Chidambaram Stadium", "Mahendra Iyer"),
        ("TM03", "Bengaluru Challengers", "BC", "Bengaluru", "M. Chinnaswamy Stadium", "Aarav Kohli"),
        ("TM04", "Kolkata Knights", "KK", "Kolkata", "Eden Gardens", "Shreyas Chatterjee"),
        ("TM05", "Delhi Capitals", "DC", "New Delhi", "Arun Jaitley Stadium", "Rishabh Malhotra"),
        ("TM06", "Rajasthan Royals", "RR", "Jaipur", "Sawai Mansingh Stadium", "Sanju Rathore"),
        ("TM07", "Punjab Lions", "PL", "Mohali", "IS Bindra Stadium", "Shikhar Gill"),
        ("TM08", "Hyderabad Sunrisers", "HS", "Hyderabad", "Rajiv Gandhi Intl Stadium", "Pat Cummins-Rao"),
    ]
    return pd.DataFrame(
        teams,
        columns=[
            "team_id",
            "team_name",
            "team_code",
            "home_city",
            "home_stadium",
            "captain_name",
        ],
    )


def build_players() -> pd.DataFrame:
    # 5 players per team = 40 players
    roster = [
        # TM01 Mumbai Titans
        ("PL001", "Rohan Deshmukh", "TM01", "Batter", "Right-Hand Bat", "Right-Arm Offbreak", "India", 31),
        ("PL002", "Ishan Kulkarni", "TM01", "Wicketkeeper", "Left-Hand Bat", "None", "India", 26),
        ("PL003", "Surya Bhosale", "TM01", "Batter", "Right-Hand Bat", "Right-Arm Medium", "India", 30),
        ("PL004", "Hardik Pandya-Rao", "TM01", "All-Rounder", "Right-Hand Bat", "Right-Arm Fast-Medium", "India", 29),
        ("PL005", "Vikram Bumrah", "TM01", "Bowler", "Right-Hand Bat", "Right-Arm Fast", "India", 28),
        # TM02 Chennai Kings
        ("PL006", "Ruturaj Nair", "TM02", "Batter", "Right-Hand Bat", "Right-Arm Offbreak", "India", 27),
        ("PL007", "Devon Conway-Roy", "TM02", "Batter", "Left-Hand Bat", "None", "New Zealand", 30),
        ("PL008", "Mahendra Iyer", "TM02", "Wicketkeeper", "Right-Hand Bat", "Right-Arm Medium", "India", 36),
        ("PL009", "Ravindra Jadeja-Sen", "TM02", "All-Rounder", "Left-Hand Bat", "Left-Arm Orthodox", "India", 32),
        ("PL010", "Deepak Chahar-Das", "TM02", "Bowler", "Right-Hand Bat", "Right-Arm Fast-Medium", "India", 29),
        # TM03 Bengaluru Challengers
        ("PL011", "Aarav Kohli", "TM03", "Batter", "Right-Hand Bat", "Right-Arm Medium", "India", 33),
        ("PL012", "Faf du Plessis-V", "TM03", "Batter", "Right-Hand Bat", "Legbreak", "South Africa", 34),
        ("PL013", "Glenn Maxwell-K", "TM03", "All-Rounder", "Right-Hand Bat", "Right-Arm Offbreak", "Australia", 31),
        ("PL014", "Dinesh Karthik-P", "TM03", "Wicketkeeper", "Right-Hand Bat", "None", "India", 35),
        ("PL015", "Mohammed Siraj-Ali", "TM03", "Bowler", "Right-Hand Bat", "Right-Arm Fast", "India", 28),
        # TM04 Kolkata Knights
        ("PL016", "Shreyas Chatterjee", "TM04", "Batter", "Right-Hand Bat", "Legbreak", "India", 29),
        ("PL017", "Nitish Rana-Bose", "TM04", "Batter", "Left-Hand Bat", "Right-Arm Offbreak", "India", 28),
        ("PL018", "Andre Russell-M", "TM04", "All-Rounder", "Right-Hand Bat", "Right-Arm Fast", "West Indies", 33),
        ("PL019", "Sunil Narine-B", "TM04", "All-Rounder", "Left-Hand Bat", "Right-Arm Offbreak", "West Indies", 34),
        ("PL020", "Varun Chakravarthy-S", "TM04", "Bowler", "Right-Hand Bat", "Legbreak Googly", "India", 30),
        # TM05 Delhi Capitals
        ("PL021", "Prithvi Shaw-V", "TM05", "Batter", "Right-Hand Bat", "Right-Arm Offbreak", "India", 25),
        ("PL022", "David Warner-J", "TM05", "Batter", "Left-Hand Bat", "Legbreak", "Australia", 34),
        ("PL023", "Rishabh Malhotra", "TM05", "Wicketkeeper", "Left-Hand Bat", "None", "India", 27),
        ("PL024", "Axar Patel-N", "TM05", "All-Rounder", "Left-Hand Bat", "Left-Arm Orthodox", "India", 29),
        ("PL025", "Kuldeep Yadav-R", "TM05", "Bowler", "Left-Hand Bat", "Left-Arm Wrist Spin", "India", 28),
        # TM06 Rajasthan Royals
        ("PL026", "Yashasvi Jaiswal-K", "TM06", "Batter", "Left-Hand Bat", "Legbreak", "India", 23),
        ("PL027", "Jos Buttler-T", "TM06", "Wicketkeeper", "Right-Hand Bat", "None", "England", 32),
        ("PL028", "Sanju Rathore", "TM06", "Wicketkeeper", "Right-Hand Bat", "None", "India", 29),
        ("PL029", "Riyan Parag-D", "TM06", "All-Rounder", "Right-Hand Bat", "Legbreak", "India", 23),
        ("PL030", "Yuzvendra Chahal-G", "TM06", "Bowler", "Right-Hand Bat", "Legbreak Googly", "India", 31),
        # TM07 Punjab Lions
        ("PL031", "Shikhar Gill", "TM07", "Batter", "Left-Hand Bat", "Right-Arm Offbreak", "India", 34),
        ("PL032", "Jonny Bairstow-L", "TM07", "Wicketkeeper", "Right-Hand Bat", "None", "England", 31),
        ("PL033", "Liam Livingstone-P", "TM07", "All-Rounder", "Right-Hand Bat", "Legbreak", "England", 29),
        ("PL034", "Sam Curran-R", "TM07", "All-Rounder", "Left-Hand Bat", "Left-Arm Fast-Medium", "England", 26),
        ("PL035", "Arshdeep Singh-T", "TM07", "Bowler", "Left-Hand Bat", "Left-Arm Fast-Medium", "India", 25),
        # TM08 Hyderabad Sunrisers
        ("PL036", "Abhishek Sharma-B", "TM08", "All-Rounder", "Left-Hand Bat", "Left-Arm Orthodox", "India", 24),
        ("PL037", "Travis Head-M", "TM08", "Batter", "Left-Hand Bat", "Right-Arm Offbreak", "Australia", 29),
        ("PL038", "Heinrich Klaasen-S", "TM08", "Wicketkeeper", "Right-Hand Bat", "None", "South Africa", 31),
        ("PL039", "Pat Cummins-Rao", "TM08", "Bowler", "Right-Hand Bat", "Right-Arm Fast", "Australia", 30),
        ("PL040", "Bhuvneshwar Kumar-S", "TM08", "Bowler", "Right-Hand Bat", "Right-Arm Fast-Medium", "India", 33),
    ]
    return pd.DataFrame(
        roster,
        columns=[
            "player_id",
            "player_name",
            "team_id",
            "role",
            "batting_style",
            "bowling_style",
            "nationality",
            "age",
        ],
    )


def build_matches(teams_df: pd.DataFrame, rng: random.Random) -> pd.DataFrame:
    team_ids = teams_df["team_id"].tolist()
    team_meta = teams_df.set_index("team_id").to_dict("index")

    matches = []
    match_counter = 1
    for season_idx, season_year in enumerate([2022, 2023, 2024]):
        start_dt = date(season_year, 3, 26)
        # Generate 30 league + playoff matches per season (90 total)
        pairings = []
        for i in range(len(team_ids)):
            for j in range(i + 1, len(team_ids)):
                pairings.append((team_ids[i], team_ids[j]))
        rng.shuffle(pairings)
        # 28 round-robin + 2 extra playoff fixtures = 30 matches
        selected_pairs = pairings[:28] + pairings[:2]

        for idx, (t1, t2) in enumerate(selected_pairs):
            if idx % 2 == 1:
                t1, t2 = t2, t1
            m_date = start_dt + timedelta(days=idx * 2 + (idx % 2))
            venue = team_meta[t1]["home_stadium"]
            city = team_meta[t1]["home_city"]
            toss_winner = rng.choice([t1, t2])
            toss_decision = rng.choice(["Bat", "Field"])
            winner = rng.choice([t1, t2])
            win_margin_type = rng.choice(["Runs", "Wickets"])
            win_margin = rng.randint(4, 58) if win_margin_type == "Runs" else rng.randint(2, 9)
            matches.append(
                {
                    "match_id": f"M{match_counter:04d}",
                    "season_year": season_year,
                    "match_date": m_date.strftime("%Y-%m-%d"),
                    "venue": venue,
                    "city": city,
                    "team1_id": t1,
                    "team2_id": t2,
                    "toss_winner_id": toss_winner,
                    "toss_decision": toss_decision,
                    "winner_team_id": winner,
                    "win_margin_type": win_margin_type,
                    "win_margin": win_margin,
                }
            )
            match_counter += 1
    return pd.DataFrame(matches)


def generate_innings(
    matches_df: pd.DataFrame,
    players_df: pd.DataFrame,
    rng: random.Random,
    np_rng: np.random.Generator,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    batting_rows = []
    bowling_rows = []

    team_players = {
        tid: grp.sort_values("player_id").to_dict("records")
        for tid, grp in players_df.groupby("team_id")
    }

    bat_id = 1
    bowl_id = 1

    # Skill multipliers so star batters/bowlers stand out realistically
    star_batters = {"PL001", "PL003", "PL006", "PL011", "PL022", "PL026", "PL027", "PL037", "PL038"}
    star_bowlers = {"PL005", "PL009", "PL015", "PL020", "PL025", "PL030", "PL035", "PL039"}

    for _, m in matches_df.iterrows():
        match_id = m["match_id"]
        season = int(m["season_year"])
        t1, t2 = m["team1_id"], m["team2_id"]

        for innings_no, (bat_team, bowl_team) in enumerate([(t1, t2), (t2, t1)], start=1):
            bat_roster = team_players[bat_team]
            bowl_roster = [
                p for p in team_players[bowl_team] if p["role"] in ("Bowler", "All-Rounder")
            ]
            # Ensure 4 bowlers bowl in each innings
            if len(bowl_roster) < 4:
                extra = [p for p in team_players[bowl_team] if p not in bowl_roster]
                bowl_roster.extend(extra[: 4 - len(bowl_roster)])
            bowl_roster = bowl_roster[:4]

            # Batting innings for all 5 roster players of batting team
            for pos, player in enumerate(bat_roster, start=1):
                pid = player["player_id"]
                role = player["role"]
                is_star = pid in star_batters

                if role in ("Batter", "Wicketkeeper"):
                    mean_runs = 36 if is_star else 25
                elif role == "All-Rounder":
                    mean_runs = 22
                else:
                    mean_runs = 9

                # Not-out probability higher for lower-order & finishers
                not_out_prob = 0.34 if pos >= 4 else 0.18
                not_out = 1 if rng.random() < not_out_prob else 0

                runs = max(0, int(np_rng.gamma(shape=1.7, scale=mean_runs / 1.7)))
                if runs > 118:
                    runs = rng.randint(85, 118)

                # Strike rate roughly 115 - 175 for batters, 95 - 140 for bowlers
                target_sr = rng.uniform(124, 168) if role != "Bowler" else rng.uniform(90, 138)
                balls = max(1, int(round(runs / (target_sr / 100.0)))) if runs > 0 else rng.randint(1, 5)

                # Boundaries consistent with runs_scored
                max_sixes = runs // 6
                sixes = min(max_sixes, int(np_rng.poisson(lam=max(0.3, runs / 22.0))))
                rem_runs = runs - sixes * 6
                max_fours = rem_runs // 4
                fours = min(max_fours, int(np_rng.poisson(lam=max(0.5, rem_runs / 9.0))))

                dismissal = (
                    "Not Out"
                    if not_out == 1
                    else rng.choices(
                        ["Caught", "Bowled", "LBW", "Run Out", "Stumped"],
                        weights=[0.56, 0.20, 0.12, 0.08, 0.04],
                    )[0]
                )

                batting_rows.append(
                    {
                        "batting_id": f"BAT{bat_id:05d}",
                        "match_id": match_id,
                        "season_year": season,
                        "player_id": pid,
                        "team_id": bat_team,
                        "opponent_team_id": bowl_team,
                        "innings_no": innings_no,
                        "batting_position": pos,
                        "runs_scored": runs,
                        "balls_faced": balls,
                        "fours": fours,
                        "sixes": sixes,
                        "not_out": not_out,
                        "dismissal_type": dismissal,
                    }
                )
                bat_id += 1

            # Bowling innings for 4 bowlers
            overs_options = [4.0, 4.0, 3.0, 4.0]
            for idx, bowler in enumerate(bowl_roster):
                pid = bowler["player_id"]
                overs = overs_options[idx] if idx < len(overs_options) else 3.0
                if rng.random() < 0.2:
                    overs = rng.choice([2.0, 3.3, 3.4, 4.0])
                whole_overs = int(overs)
                part_balls = int(round((overs - whole_overs) * 10))
                balls_bowled = whole_overs * 6 + part_balls

                is_star_b = pid in star_bowlers
                econ_target = rng.uniform(6.2, 8.6) if is_star_b else rng.uniform(7.4, 10.8)
                runs_conceded = max(4, int(round((balls_bowled / 6.0) * econ_target)))
                wickets = int(
                    np_rng.choice(
                        [0, 1, 2, 3, 4],
                        p=[0.24, 0.38, 0.25, 0.10, 0.03] if is_star_b else [0.36, 0.37, 0.19, 0.06, 0.02],
                    )
                )
                maidens = 1 if (overs >= 3.0 and runs_conceded <= 18 and rng.random() < 0.25) else 0
                wides = rng.choices([0, 1, 2, 3], weights=[0.5, 0.3, 0.15, 0.05])[0]
                no_balls = rng.choices([0, 1], weights=[0.88, 0.12])[0]

                bowling_rows.append(
                    {
                        "bowling_id": f"BWL{bowl_id:05d}",
                        "match_id": match_id,
                        "season_year": season,
                        "player_id": pid,
                        "team_id": bowl_team,
                        "opponent_team_id": bat_team,
                        "innings_no": 3 - innings_no,
                        "overs_bowled": overs,
                        "balls_bowled": balls_bowled,
                        "maidens": maidens,
                        "runs_conceded": runs_conceded,
                        "wickets_taken": wickets,
                        "wides": wides,
                        "no_balls": no_balls,
                    }
                )
                bowl_id += 1

    bat_df = pd.DataFrame(batting_rows)
    bwl_df = pd.DataFrame(bowling_rows)

    # Create an intentional exact season-run tie between PL001 and PL006 in 2024
    # so SQL RANK() vs DENSE_RANK() vs ROW_NUMBER() ties are demonstrably exercised.
    p1_2024 = bat_df[(bat_df["player_id"] == "PL001") & (bat_df["season_year"] == 2024)]["runs_scored"].sum()
    p6_2024 = bat_df[(bat_df["player_id"] == "PL006") & (bat_df["season_year"] == 2024)]["runs_scored"].sum()
    diff = int(p1_2024 - p6_2024)
    if diff != 0:
        idx_target = bat_df[(bat_df["player_id"] == "PL006") & (bat_df["season_year"] == 2024)].index[0]
        new_val = int(bat_df.loc[idx_target, "runs_scored"]) + diff
        if new_val < 0:
            # Adjust PL001 upward instead
            idx_other = bat_df[(bat_df["player_id"] == "PL001") & (bat_df["season_year"] == 2024)].index[0]
            bat_df.loc[idx_other, "runs_scored"] = int(bat_df.loc[idx_other, "runs_scored"]) + abs(diff)
        else:
            bat_df.loc[idx_target, "runs_scored"] = new_val
            if int(bat_df.loc[idx_target, "balls_faced"]) < 10 and new_val > 15:
                bat_df.loc[idx_target, "balls_faced"] = max(12, int(new_val * 0.75))

    return bat_df, bwl_df


def inject_dirty_data(
    players_df: pd.DataFrame,
    matches_df: pd.DataFrame,
    bat_df: pd.DataFrame,
    bwl_df: pd.DataFrame,
    rng: random.Random,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    players_dirty = players_df.copy()
    matches_dirty = matches_df.copy()
    bat_dirty = bat_df.copy().astype({"runs_scored": "object", "balls_faced": "object", "not_out": "object", "fours": "object", "sixes": "object"})
    bwl_dirty = bwl_df.copy().astype({"balls_bowled": "object", "runs_conceded": "object"})

    # 1. Whitespace & inconsistent casing in players_dirty (8 rows)
    for idx in [0, 4, 7, 11, 15, 22, 27, 34]:
        players_dirty.loc[idx, "player_name"] = f"  {players_dirty.loc[idx, 'player_name']} "
        players_dirty.loc[idx, "role"] = str(players_dirty.loc[idx, "role"]).lower()

    # 2. Inconsistent date formats in matches_dirty (18 rows: DD/MM/YYYY and DD-Mon-YYYY)
    for i, idx in enumerate(range(0, 54, 3)):
        dt = date.fromisoformat(str(matches_dirty.loc[idx, "match_date"]))
        if i % 2 == 0:
            matches_dirty.loc[idx, "match_date"] = dt.strftime("%d/%m/%Y")
        else:
            matches_dirty.loc[idx, "match_date"] = dt.strftime("%d-%b-%Y")

    # 3. Whitespace/casing in dismissal_type in bat_dirty (24 rows)
    for idx in range(5, 240, 10):
        bat_dirty.loc[idx, "dismissal_type"] = f" {str(bat_dirty.loc[idx, 'dismissal_type']).lower()}  "

    # 4. Inconsistent not_out encoding ('Yes', 'no', 'TRUE', 'False', None) in bat_dirty (30 rows)
    encodings_yes = ["Yes", "TRUE", "yes"]
    encodings_no = ["no", "FALSE", "No"]
    for i, idx in enumerate(range(3, 300, 10)):
        val = int(bat_dirty.loc[idx, "not_out"])
        if i % 5 == 0 and val == 1:
            bat_dirty.loc[idx, "not_out"] = None
        elif val == 1:
            bat_dirty.loc[idx, "not_out"] = encodings_yes[i % len(encodings_yes)]
        else:
            bat_dirty.loc[idx, "not_out"] = encodings_no[i % len(encodings_no)]

    # 5. Missing balls_faced in bat_dirty (25 rows) and missing balls_bowled in bwl_dirty (18 rows)
    for idx in range(12, 500, 20):
        bat_dirty.loc[idx, "balls_faced"] = np.nan
    for idx in range(8, 360, 20):
        bwl_dirty.loc[idx, "balls_bowled"] = np.nan

    # 6. Placeholder strings ('-', 'NA') in fours / sixes (12 rows)
    for i, idx in enumerate(range(14, 250, 20)):
        if i % 2 == 0:
            bat_dirty.loc[idx, "fours"] = "-"
        else:
            bat_dirty.loc[idx, "sixes"] = "NA"

    # 7. Negative anomalies in runs_scored (5 rows) and runs_conceded (5 rows)
    for idx in [19, 89, 179, 269, 359]:
        bat_dirty.loc[idx, "runs_scored"] = -abs(int(bat_dirty.loc[idx, "runs_scored"]) or 4)
    for idx in [21, 91, 161, 231, 301]:
        bwl_dirty.loc[idx, "runs_conceded"] = -abs(int(bwl_dirty.loc[idx, "runs_conceded"]) or 12)

    # 8. Missing dismissal_type when not_out == 1 (8 rows)
    not_out_indices = bat_dirty[bat_dirty["not_out"].isin([1, "Yes", "TRUE", "yes"])].index[:8]
    for idx in not_out_indices:
        bat_dirty.loc[idx, "dismissal_type"] = np.nan

    # 9. Duplicate rows (10 batting duplicates, 6 bowling duplicates)
    dup_bat = bat_dirty.iloc[[10, 45, 95, 140, 210, 280, 340, 410, 505, 620]].copy()
    bat_dirty = pd.concat([bat_dirty, dup_bat], ignore_index=True)

    dup_bwl = bwl_dirty.iloc[[15, 75, 135, 195, 255, 315]].copy()
    bwl_dirty = pd.concat([bwl_dirty, dup_bwl], ignore_index=True)

    return players_dirty, matches_dirty, bat_dirty, bwl_dirty


def main() -> None:
    os.makedirs(RAW_DIR, exist_ok=True)
    rng = random.Random(SEED)
    np_rng = np.random.default_rng(SEED)

    teams_df = build_teams()
    players_df = build_players()
    matches_df = build_matches(teams_df, rng)
    bat_df, bwl_df = generate_innings(matches_df, players_df, rng, np_rng)

    players_dirty, matches_dirty, bat_dirty, bwl_dirty = inject_dirty_data(
        players_df, matches_df, bat_df, bwl_df, rng
    )

    # Save raw CSV files
    teams_df.to_csv(RAW_DIR / "dim_teams.csv", index=False)
    players_dirty.to_csv(RAW_DIR / "dim_players.csv", index=False)
    matches_dirty.to_csv(RAW_DIR / "dim_matches.csv", index=False)
    bat_dirty.to_csv(RAW_DIR / "fact_batting_innings.csv", index=False)
    bwl_dirty.to_csv(RAW_DIR / "fact_bowling_innings.csv", index=False)

    # Save raw multi-sheet Excel workbook
    xlsx_path = RAW_DIR / "ipl_cricket_raw.xlsx"
    with pd.ExcelWriter(xlsx_path, engine="openpyxl") as writer:
        teams_df.to_excel(writer, sheet_name="dim_teams", index=False)
        players_dirty.to_excel(writer, sheet_name="dim_players", index=False)
        matches_dirty.to_excel(writer, sheet_name="dim_matches", index=False)
        bat_dirty.to_excel(writer, sheet_name="fact_batting_innings", index=False)
        bwl_dirty.to_excel(writer, sheet_name="fact_bowling_innings", index=False)

    print(f"Generated raw dataset in {RAW_DIR}")
    print(f"  dim_teams: {len(teams_df)} rows")
    print(f"  dim_players: {len(players_dirty)} rows")
    print(f"  dim_matches: {len(matches_dirty)} rows")
    print(f"  fact_batting_innings: {len(bat_dirty)} rows")
    print(f"  fact_bowling_innings: {len(bwl_dirty)} rows")
    print(f"  Excel workbook: {xlsx_path}")


if __name__ == "__main__":
    main()
