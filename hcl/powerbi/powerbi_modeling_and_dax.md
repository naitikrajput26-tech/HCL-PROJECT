# Power BI Desktop: Data Modeling & DAX Guide (P12)

Use these click-by-click steps to build your `.pbix` file from the cleaned CSVs in `data/clean/`.

## Part A: Load `data/clean` CSVs
1. Open **Power BI Desktop** -> click **Get data** -> **Text/CSV**.
2. Load these 6 files one by one (click **Load** directly since Python has already cleaned them):
   - `data/clean/dim_date.csv`
   - `data/clean/dim_teams.csv`
   - `data/clean/dim_players.csv`
   - `data/clean/dim_matches.csv`
   - `data/clean/fact_batting_innings.csv`
   - `data/clean/fact_bowling_innings.csv`
3. In **Data View**, verify `dim_date[date_key]` and `dim_matches[match_date]` have Data Type = **Date** (`YYYY-MM-DD`).

## Part B: Set Relationships for the Star Schema
1. Switch to **Model View** (left icon bar).
2. Create / verify these **One-to-Many (`1:*`) single-direction** relationships:
   - `dim_date[date_key]` (1) -> `dim_matches[match_date]` (*) *(Active)*
   - `dim_matches[match_id]` (1) -> `fact_batting_innings[match_id]` (*) *(Active)*
   - `dim_matches[match_id]` (1) -> `fact_bowling_innings[match_id]` (*) *(Active)*
   - `dim_players[player_id]` (1) -> `fact_batting_innings[player_id]` (*) *(Active)*
   - `dim_players[player_id]` (1) -> `fact_bowling_innings[player_id]` (*) *(Active)*
   - `dim_teams[team_id]` (1) -> `dim_players[team_id]` (*) *(Active)*
   - *(Note: If you also link `dim_teams[team_id]` directly to `fact_batting_innings[team_id]`, Power BI will mark it inactive to avoid ambiguity with `dim_players -> dim_teams`—keep `dim_teams -> dim_players -> facts` as the active path, or use `USERELATIONSHIP` when analyzing opponent teams.)*

## Part C: Mark `dim_date` as Date Table
1. In **Model View** or **Data View**, select the `dim_date` table.
2. On the top ribbon, click **Table tools** -> **Mark as date table** -> **Mark as date table**.
3. In the dialog, choose `date_key` as the Date column and click **OK**.

---

## Part D: DAX Measures (Create a `_Measures` table via *Enter Data*)

```dax
Total Runs = SUM(fact_batting_innings[runs_scored])
-- Sums all runs scored across filtered batting innings.

Total Dismissals = CALCULATE(COUNTROWS(fact_batting_innings), fact_batting_innings[not_out] = 0)
-- Counts only innings where the batter was dismissed (not_out = 0).

Not Out Innings = CALCULATE(COUNTROWS(fact_batting_innings), fact_batting_innings[not_out] = 1)
-- Counts innings where the batter finished unbeaten.

Batting Average = DIVIDE([Total Runs], [Total Dismissals], BLANK())
-- Divides total runs by dismissals, returning BLANK safely when dismissals = 0.

Strike Rate =
VAR ObservedRuns =
    CALCULATE(
        SUM(fact_batting_innings[runs_scored]),
        NOT(ISBLANK(fact_batting_innings[balls_faced])),
        fact_batting_innings[balls_faced] > 0
    )
VAR ObservedBalls =
    CALCULATE(
        SUM(fact_batting_innings[balls_faced]),
        NOT(ISBLANK(fact_batting_innings[balls_faced])),
        fact_batting_innings[balls_faced] > 0
    )
RETURN
    DIVIDE(ObservedRuns * 100, ObservedBalls, BLANK())
-- Computes strike rate strictly over innings with non-missing balls_faced.

Boundary Percentage =
DIVIDE(SUM(fact_batting_innings[boundary_runs]), [Total Runs], 0)
-- Calculates the share of total runs scored via 4s and 6s (format as Percentage).

Total Wickets = SUM(fact_bowling_innings[wickets_taken])
-- Sums total wickets claimed across filtered bowling spells.

Bowling Economy =
VAR RunsConc = SUM(fact_bowling_innings[runs_conceded])
VAR OversBowled = DIVIDE(SUM(fact_bowling_innings[balls_bowled]), 6, 0)
RETURN
    DIVIDE(RunsConc, OversBowled, BLANK())
-- Computes runs conceded per 6-ball over across filtered bowling innings.

Season Run Rank =
IF(
    HASONEVALUE(dim_players[player_id]),
    RANKX(ALLSELECTED(dim_players), [Total Runs], , DESC, SKIP),
    BLANK()
)
-- Ranks selected players by Total Runs descending using standard competition ranking (ties handled via SKIP).
```
