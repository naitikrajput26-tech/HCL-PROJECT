# Data Quality Report

Generated automatically by `src/clean_data.py`.

## Summary of Row Counts

- `dim_teams`: 8 raw -> 8 clean
- `dim_players`: 40 raw -> 40 clean
- `dim_matches`: 90 raw -> 90 clean
- `dim_date`: 791 calendar days generated
- `fact_batting_innings`: 910 raw -> 900 clean
- `fact_bowling_innings`: 726 raw -> 720 clean

## Issues Detected & Cleaning Rules Applied

| Issue | Rule Applied | Rows Affected |
|---|---|---:|
| Leading/trailing whitespace in dim_players.player_name | Strip leading/trailing spaces and collapse internal whitespace | 8 |
| Inconsistent casing in dim_players.role | Normalize role values to Title Case via canonical lookup map | 8 |
| Mixed date formats (DD/MM/YYYY, DD-Mon-YYYY) in dim_matches.match_date | Parse mixed date strings and format uniformly as ISO YYYY-MM-DD | 18 |
| Duplicate batting records on (match_id, player_id, innings_no) | Deduplicate on natural key keeping first occurrence and log count | 10 |
| Whitespace and casing inconsistencies in fact_batting_innings.dismissal_type | Trim whitespace and map dismissal_type to canonical Title Case | 23 |
| Mixed boolean/text/missing encodings in fact_batting_innings.not_out | Map Yes/TRUE/no/FALSE/NULL encodings to integer 0 or 1 | 30 |
| Missing dismissal_type for not-out innings | Fill missing dismissal_type with 'Not Out' when not_out == 1 | 8 |
| Non-numeric placeholders ('-', 'NA') in batting boundary columns | Coerce placeholder strings in fours/sixes to integer 0 | 6 |
| Negative values in fact_batting_innings.runs_scored | Take absolute value for negative runs_scored sign-entry errors | 5 |
| Missing balls_faced values in fact_batting_innings | Retain rows, keep balls_faced NULL, and set balls_data_missing_flag=1 | 25 |
| Duplicate bowling records on (match_id, player_id, innings_no) | Deduplicate on natural key keeping first occurrence and log count | 6 |
| Negative values in fact_bowling_innings.runs_conceded | Take absolute value for negative runs_conceded sign-entry errors | 5 |
| Missing balls_bowled in fact_bowling_innings | Derive balls_bowled from overs_bowled and set balls_data_missing_flag=1 | 18 |

## Policy on Missing Values
- No batting or bowling records were silently dropped for missing ball-tracking data.
- Rows with missing `balls_faced` retain `NULL` (`NaN`) in `balls_faced` and `strike_rate`, flagged with `balls_data_missing_flag = 1`, while still contributing `runs_scored`, `fours`, `sixes`, and `not_out` to season/career totals.