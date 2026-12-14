# ER & Star Schema Diagram Guide

## 1. Star Schema Architecture
- **Fact Tables (Grain = 1 row per player per match innings):**
  - `fact_batting_innings` (`batting_id` PK)
  - `fact_bowling_innings` (`bowling_id` PK)
- **Dimension Tables:**
  - `dim_date` (`date_key` PK)
  - `dim_teams` (`team_id` PK)
  - `dim_players` (`player_id` PK)
  - `dim_matches` (`match_id` PK, snowflake/outrigger link to `dim_date` and `dim_teams`)

## 2. Mermaid ER Diagram

```mermaid
erDiagram
    DIM_DATE ||--o{ DIM_MATCHES : "match_date"
    DIM_TEAMS ||--o{ DIM_PLAYERS : "belongs_to"
    DIM_TEAMS ||--o{ DIM_MATCHES : "team1 / team2 / winner"
    DIM_MATCHES ||--o{ FACT_BATTING_INNINGS : "match_id"
    DIM_PLAYERS ||--o{ FACT_BATTING_INNINGS : "player_id"
    DIM_TEAMS ||--o{ FACT_BATTING_INNINGS : "team_id / opponent"
    DIM_MATCHES ||--o{ FACT_BOWLING_INNINGS : "match_id"
    DIM_PLAYERS ||--o{ FACT_BOWLING_INNINGS : "player_id"
    DIM_TEAMS ||--o{ FACT_BOWLING_INNINGS : "team_id / opponent"

    DIM_DATE {
        string date_key PK
        int year
        int month_num
        string year_month
    }
    DIM_TEAMS {
        string team_id PK
        string team_name
        string team_code
        string home_city
    }
    DIM_PLAYERS {
        string player_id PK
        string player_name
        string team_id FK
        string role
        string nationality
    }
    DIM_MATCHES {
        string match_id PK
        int season_year
        string match_date FK
        string team1_id FK
        string team2_id FK
        string winner_team_id FK
    }
    FACT_BATTING_INNINGS {
        string batting_id PK
        string match_id FK
        string player_id FK
        string team_id FK
        int runs_scored
        int balls_faced
        int fours
        int sixes
        int not_out
        float strike_rate
    }
    FACT_BOWLING_INNINGS {
        string bowling_id PK
        string match_id FK
        string player_id FK
        string team_id FK
        float overs_bowled
        int balls_bowled
        int runs_conceded
        int wickets_taken
        float economy_rate
    }
```

## 3. How to Draw This in draw.io
1. Open [app.diagrams.net](https://app.diagrams.net/) and choose **Blank Diagram**.
2. Enable the **Entity Relation** shape library on the left sidebar (`+ More Shapes -> Software -> Entity Relation`).
3. Place two **Entity** boxes in the center-bottom/right for `fact_batting_innings` and `fact_bowling_innings` (use a light blue header).
4. Surround them in a star layout with the four dimension boxes (`dim_players` top, `dim_teams` left, `dim_matches` right, `dim_date` linked to `dim_matches`).
5. Connect each dimension PK to the corresponding fact FK using Crow's Foot **1-to-Many (`1` to `0..*`)** connectors:
   - `dim_players.player_id` (1) -> `fact_batting_innings.player_id` (*) and `fact_bowling_innings.player_id` (*)
   - `dim_matches.match_id` (1) -> `fact_batting_innings.match_id` (*) and `fact_bowling_innings.match_id` (*)
   - `dim_teams.team_id` (1) -> `fact_batting_innings.team_id` (*) [active] and `opponent_team_id` (*) [dashed/inactive in Power BI]
   - `dim_date.date_key` (1) -> `dim_matches.match_date` (*)
6. Export as PNG/SVG (`reports/er_star_schema.png`) for your submission and slides.

## 4. Key SQLite vs. Oracle Schema Differences
| Feature | SQLite (`sql/schema.sql`) | Oracle (`sql/oracle_schema.sql`) |
|---|---|---|
| String / Numeric Types | `TEXT`, `INTEGER`, `REAL` | `VARCHAR2(n)`, `NUMBER(p)`, `NUMBER(p,s)` |
| Dates | `TEXT` (`YYYY-MM-DD`) | Native `DATE` type |
| Drop-if-exists | `DROP TABLE IF EXISTS ...` | PL/SQL `USER_TABLES` loop + `CASCADE CONSTRAINTS PURGE` |
| Null handling in SQL | `COALESCE()` | `NVL()` or `COALESCE()` |
| Row limiting | `LIMIT n` | `FETCH FIRST n ROWS ONLY` |
| Division precision | Needs `CAST(... AS REAL)` | Native floating-point `NUMBER` division |
