# Oracle Database Load Guide (SQL*Loader & SQL Developer)

This guide explains how to load the cleaned CSV files from `data/clean/` into Oracle after running `sql/oracle_schema.sql`.

## Load Order (Respecting Foreign Keys)
1. `dim_date.csv` -> `DIM_DATE`
2. `dim_teams.csv` -> `DIM_TEAMS`
3. `dim_players.csv` -> `DIM_PLAYERS`
4. `dim_matches.csv` -> `DIM_MATCHES`
5. `fact_batting_innings.csv` -> `FACT_BATTING_INNINGS`
6. `fact_bowling_innings.csv` -> `FACT_BOWLING_INNINGS`

## Option A: SQL*Loader Control File Example (`fact_batting_innings.ctl`)

```text
OPTIONS (SKIP=1)
LOAD DATA
INFILE '../data/clean/fact_batting_innings.csv'
TRUNCATE INTO TABLE fact_batting_innings
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    batting_id,
    match_id,
    season_year,
    player_id,
    team_id,
    opponent_team_id,
    innings_no,
    batting_position,
    runs_scored,
    balls_faced,
    fours,
    sixes,
    not_out,
    dismissal_type,
    balls_data_missing_flag,
    boundary_runs,
    strike_rate
)
```

For `DIM_DATE` and `DIM_MATCHES`, specify the ISO date format mask in the control file:
```text
match_date DATE "YYYY-MM-DD"
```

Run SQL*Loader from the `sql/` folder:
```bash
sqlldr userid=username/password@XE control=fact_batting_innings.ctl log=fact_batting.log
```

## Option B: Oracle SQL Developer GUI Import
1. Right-click each target table in **Connections -> Tables** and choose **Import Data...**.
2. Select the matching CSV in `data/clean/`.
3. Keep `Header` checked and set Date Format to `YYYY-MM-DD` for `date_key` and `match_date`.
4. After loading all 6 tables, run `sql/oracle_views.sql` and `sql/oracle_queries.sql`.
