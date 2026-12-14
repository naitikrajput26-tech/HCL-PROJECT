# Dataset Overview & Data Dictionary

## Dataset Source & License
- **Source:** 100% synthetic agent-generated cricket dataset created by `src/generate_dataset.py` (seed `42`)—no external Kaggle files used.
- **Format:** Multi-sheet Excel workbook (`data/raw/ipl_cricket_raw.xlsx`, `data/clean/ipl_cricket_clean.xlsx`) and normalized CSVs in `data/raw/` and `data/clean/`.
- **License:** MIT / Open Educational Use.

---

## Data Dictionary (Excel-Ready Table)

> Copy the Markdown table below or open the `data_dictionary` reference to paste directly into Excel.

| table | column | type | description | example/rule |
|---|---|---|---|---|
| dim_date | date_key | DATE / TEXT | Calendar date primary key (ISO YYYY-MM-DD) | `2024-03-26`; PK, contiguous tournament calendar |
| dim_date | year | INTEGER | Calendar year | `2024`; `>= 2008` |
| dim_date | month_num | INTEGER | Month number (1–12) | `3`; `BETWEEN 1 AND 12` |
| dim_date | month_name | TEXT | 3-letter month abbreviation | `Mar` |
| dim_date | year_month | TEXT | Year-month label for trends | `2024-03` |
| dim_date | day_of_week | TEXT | 3-letter weekday name | `Tue` |
| dim_date | is_weekend | INTEGER | Weekend indicator flag | `0` or `1` |
| dim_teams | team_id | TEXT | Surrogate franchise identifier | `TM01`; PK (`TM01`–`TM08`) |
| dim_teams | team_name | TEXT | Full franchise name | `Mumbai Titans`; `NOT NULL`, `UNIQUE` |
| dim_teams | team_code | TEXT | Short 2-letter franchise code | `MT`; `NOT NULL`, `UNIQUE` |
| dim_teams | home_city | TEXT | Franchise home city / region | `Mumbai` |
| dim_teams | home_stadium | TEXT | Franchise home ground | `Wankhede Stadium` |
| dim_teams | captain_name | TEXT | Franchise captain name | `Rohan Deshmukh` |
| dim_players | player_id | TEXT | Surrogate player identifier | `PL001`; PK (`PL001`–`PL040`) |
| dim_players | player_name | TEXT | Standardized player full name | `Rohan Deshmukh`; trimmed whitespace |
| dim_players | team_id | TEXT | Foreign key to `dim_teams` | `TM01`; FK -> `dim_teams(team_id)` |
| dim_players | role | TEXT | Primary squad role | `Batter`, `Bowler`, `All-Rounder`, `Wicketkeeper` |
| dim_players | batting_style | TEXT | Batting handedness | `Right-Hand Bat` / `Left-Hand Bat` |
| dim_players | bowling_style | TEXT | Bowling discipline | `Right-Arm Fast` / `Does Not Bowl` |
| dim_players | nationality | TEXT | Player country | `India`, `Australia`, etc. |
| dim_players | age | INTEGER | Player age in years | `31`; `BETWEEN 15 AND 55` |
| dim_matches | match_id | TEXT | Surrogate match identifier | `M0001`; PK (`M0001`–`M0090`) |
| dim_matches | season_year | INTEGER | IPL season year | `2022`, `2023`, `2024` |
| dim_matches | match_date | DATE / TEXT | Match date in ISO format | `2022-03-26`; FK -> `dim_date(date_key)` |
| dim_matches | venue | TEXT | Stadium name | `Wankhede Stadium` |
| dim_matches | city | TEXT | Host city | `Mumbai` |
| dim_matches | team1_id | TEXT | Home/Team 1 FK | `TM01`; `team1_id <> team2_id` |
| dim_matches | team2_id | TEXT | Away/Team 2 FK | `TM02`; FK -> `dim_teams(team_id)` |
| dim_matches | toss_winner_id | TEXT | Toss-winning team FK | `TM01`; FK -> `dim_teams(team_id)` |
| dim_matches | toss_decision | TEXT | Toss choice | `Bat` or `Field` |
| dim_matches | winner_team_id | TEXT | Match winner FK | `TM02`; FK -> `dim_teams(team_id)` |
| dim_matches | win_margin_type | TEXT | Victory margin unit | `Runs` or `Wickets` |
| dim_matches | win_margin | INTEGER | Numeric victory margin | `18`; `> 0` |
| fact_batting_innings | batting_id | TEXT | Batting record PK | `BAT00001`; PK |
| fact_batting_innings | match_id | TEXT | Match FK | `M0001`; FK -> `dim_matches(match_id)` |
| fact_batting_innings | season_year | INTEGER | Season year | `2022` |
| fact_batting_innings | player_id | TEXT | Batter FK | `PL001`; FK -> `dim_players(player_id)` |
| fact_batting_innings | team_id | TEXT | Batting team FK | `TM01`; FK -> `dim_teams(team_id)` |
| fact_batting_innings | opponent_team_id | TEXT | Fielding team FK | `TM02`; FK -> `dim_teams(team_id)` |
| fact_batting_innings | innings_no | INTEGER | Match innings number | `1` or `2`; unique with `(match_id, player_id)` |
| fact_batting_innings | batting_position | INTEGER | Batting order slot | `1`–`11` |
| fact_batting_innings | runs_scored | INTEGER | Runs scored in innings | `45`; `>= 0` |
| fact_batting_innings | balls_faced | INTEGER | Deliveries faced (nullable) | `29` or `NULL` if tracking missing |
| fact_batting_innings | fours | INTEGER | Number of 4s hit | `5`; `>= 0` |
| fact_batting_innings | sixes | INTEGER | Number of 6s hit | `2`; `>= 0` |
| fact_batting_innings | not_out | INTEGER | Not-out indicator | `0` (dismissed) or `1` (not out) |
| fact_batting_innings | dismissal_type | TEXT | Mode of dismissal | `Caught`, `Bowled`, `LBW`, `Run Out`, `Stumped`, `Not Out` |
| fact_batting_innings | balls_data_missing_flag | INTEGER | Missing balls tracking flag | `0` or `1` |
| fact_batting_innings | boundary_runs | INTEGER | Derived `fours*4 + sixes*6` | `32`; `>= 0` |
| fact_batting_innings | strike_rate | REAL | Derived `runs/balls*100` | `155.17` or `NULL` if balls missing |
| fact_bowling_innings | bowling_id | TEXT | Bowling record PK | `BWL00001`; PK |
| fact_bowling_innings | match_id | TEXT | Match FK | `M0001`; FK -> `dim_matches(match_id)` |
| fact_bowling_innings | season_year | INTEGER | Season year | `2022` |
| fact_bowling_innings | player_id | TEXT | Bowler FK | `PL005`; FK -> `dim_players(player_id)` |
| fact_bowling_innings | team_id | TEXT | Bowling team FK | `TM01`; FK -> `dim_teams(team_id)` |
| fact_bowling_innings | opponent_team_id | TEXT | Batting team FK | `TM02`; FK -> `dim_teams(team_id)` |
| fact_bowling_innings | innings_no | INTEGER | Match innings number | `1` or `2`; unique with `(match_id, player_id)` |
| fact_bowling_innings | overs_bowled | REAL | Cricket overs bowled | `4.0`, `3.4`; `> 0` |
| fact_bowling_innings | balls_bowled | INTEGER | Legal balls bowled | `24`; derived if missing |
| fact_bowling_innings | maidens | INTEGER | Maiden overs bowled | `0`; `>= 0` |
| fact_bowling_innings | runs_conceded | INTEGER | Runs conceded in spell | `28`; `>= 0` |
| fact_bowling_innings | wickets_taken | INTEGER | Wickets claimed | `2`; `0`–`10` |
| fact_bowling_innings | wides | INTEGER | Wide balls bowled | `1`; `>= 0` |
| fact_bowling_innings | no_balls | INTEGER | No-balls bowled | `0`; `>= 0` |
| fact_bowling_innings | balls_data_missing_flag | INTEGER | Reconstructed balls flag | `0` or `1` |
| fact_bowling_innings | economy_rate | REAL | Derived `runs / (balls/6)` | `7.00` |
