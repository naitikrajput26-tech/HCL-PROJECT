-- Analytical SQL Queries for IPL / Cricket Player Performance Dashboard (Oracle SQL)
-- Key Oracle differences from SQLite:
-- 1. COALESCE/NVL for nulls; NULLIF works identically in Oracle
-- 2. No CAST(... AS REAL); arithmetic on NUMBER preserves floating-point precision natively
-- 3. LIMIT n -> FETCH FIRST n ROWS ONLY (Oracle 12c+)
-- 4. Date formatting uses TO_CHAR(match_date, 'YYYY-MM')

-- Q1: Top 15 batters overall with Not-Out aware Batting Average, Strike Rate, and RANK vs DENSE_RANK
SELECT
    p.player_id,
    p.player_name,
    t.team_code,
    p.role,
    COUNT(*) AS innings_played,
    SUM(b.not_out) AS not_outs,
    SUM(CASE WHEN b.not_out = 0 THEN 1 ELSE 0 END) AS dismissals,
    SUM(b.runs_scored) AS total_runs,
    MAX(b.runs_scored) AS highest_score,
    ROUND(
        SUM(b.runs_scored) / NULLIF(SUM(CASE WHEN b.not_out = 0 THEN 1 ELSE 0 END), 0),
        2
    ) AS batting_average,
    ROUND(
        (SUM(CASE WHEN b.balls_faced IS NOT NULL THEN b.runs_scored ELSE 0 END) * 100) /
        NULLIF(SUM(NVL(b.balls_faced, 0)), 0),
        2
    ) AS strike_rate,
    SUM(b.fours) AS total_fours,
    SUM(b.sixes) AS total_sixes,
    RANK() OVER (ORDER BY SUM(b.runs_scored) DESC) AS run_rank,
    DENSE_RANK() OVER (ORDER BY SUM(b.runs_scored) DESC) AS run_dense_rank
FROM fact_batting_innings b
JOIN dim_players p ON b.player_id = p.player_id
JOIN dim_teams t ON b.team_id = t.team_id
GROUP BY p.player_id, p.player_name, t.team_code, p.role
ORDER BY total_runs DESC, batting_average DESC
FETCH FIRST 15 ROWS ONLY;

-- Q2: Top 5 batting performers per season with RANK() / DENSE_RANK() tie handling
WITH season_batting AS (
    SELECT
        b.season_year,
        p.player_id,
        p.player_name,
        t.team_code,
        COUNT(*) AS innings,
        SUM(b.not_out) AS not_outs,
        SUM(b.runs_scored) AS season_runs,
        ROUND(
            SUM(b.runs_scored) / NULLIF(SUM(CASE WHEN b.not_out = 0 THEN 1 ELSE 0 END), 0),
            2
        ) AS batting_average,
        ROUND(
            (SUM(CASE WHEN b.balls_faced IS NOT NULL THEN b.runs_scored ELSE 0 END) * 100) /
            NULLIF(SUM(NVL(b.balls_faced, 0)), 0),
            2
        ) AS strike_rate
    FROM fact_batting_innings b
    JOIN dim_players p ON b.player_id = p.player_id
    JOIN dim_teams t ON b.team_id = t.team_id
    GROUP BY b.season_year, p.player_id, p.player_name, t.team_code
),
ranked AS (
    SELECT
        sb.*,
        RANK() OVER (PARTITION BY sb.season_year ORDER BY sb.season_runs DESC) AS season_rank,
        DENSE_RANK() OVER (PARTITION BY sb.season_year ORDER BY sb.season_runs DESC) AS season_dense_rank
    FROM season_batting sb
)
SELECT *
FROM ranked
WHERE season_rank <= 5
ORDER BY season_year DESC, season_rank ASC, player_name ASC;

-- Q3: Year-over-year batting progression using LAG()
WITH player_season AS (
    SELECT
        b.player_id,
        p.player_name,
        t.team_code,
        b.season_year,
        SUM(b.runs_scored) AS season_runs,
        ROUND(
            (SUM(CASE WHEN b.balls_faced IS NOT NULL THEN b.runs_scored ELSE 0 END) * 100) /
            NULLIF(SUM(NVL(b.balls_faced, 0)), 0),
            2
        ) AS strike_rate
    FROM fact_batting_innings b
    JOIN dim_players p ON b.player_id = p.player_id
    JOIN dim_teams t ON b.team_id = t.team_id
    GROUP BY b.player_id, p.player_name, t.team_code, b.season_year
)
SELECT
    player_id,
    player_name,
    team_code,
    season_year,
    season_runs,
    LAG(season_runs) OVER (PARTITION BY player_id ORDER BY season_year) AS prev_season_runs,
    season_runs - LAG(season_runs) OVER (PARTITION BY player_id ORDER BY season_year) AS runs_yoy_change,
    strike_rate,
    LAG(strike_rate) OVER (PARTITION BY player_id ORDER BY season_year) AS prev_season_sr
FROM player_season
ORDER BY player_id, season_year;

-- Q4: Team match performance summary with CASE tier classification
WITH team_matches AS (
    SELECT team1_id AS team_id, winner_team_id FROM dim_matches
    UNION ALL
    SELECT team2_id AS team_id, winner_team_id FROM dim_matches
),
team_agg AS (
    SELECT
        t.team_id,
        t.team_name,
        t.team_code,
        COUNT(*) AS matches_played,
        SUM(CASE WHEN tm.team_id = tm.winner_team_id THEN 1 ELSE 0 END) AS wins,
        ROUND(
            SUM(CASE WHEN tm.team_id = tm.winner_team_id THEN 100 ELSE 0 END) / COUNT(*),
            2
        ) AS win_pct
    FROM team_matches tm
    JOIN dim_teams t ON tm.team_id = t.team_id
    GROUP BY t.team_id, t.team_name, t.team_code
)
SELECT
    team_id,
    team_name,
    team_code,
    matches_played,
    wins,
    matches_played - wins AS losses,
    win_pct,
    CASE
        WHEN win_pct >= 55 THEN 'Playoff Contender'
        WHEN win_pct >= 45 THEN 'Mid-Table Competitive'
        ELSE 'Rebuilding'
    END AS performance_tier,
    RANK() OVER (ORDER BY win_pct DESC, wins DESC) AS team_rank
FROM team_agg
ORDER BY team_rank ASC;

-- Q5: Batting impact archetypes with CASE
WITH bat_profile AS (
    SELECT
        p.player_id,
        p.player_name,
        p.role,
        SUM(b.runs_scored) AS total_runs,
        SUM(b.boundary_runs) AS total_boundary_runs,
        ROUND((SUM(b.boundary_runs) * 100) / NULLIF(SUM(b.runs_scored), 0), 2) AS boundary_pct,
        ROUND(
            (SUM(CASE WHEN b.balls_faced IS NOT NULL THEN b.runs_scored ELSE 0 END) * 100) /
            NULLIF(SUM(NVL(b.balls_faced, 0)), 0),
            2
        ) AS strike_rate
    FROM fact_batting_innings b
    JOIN dim_players p ON b.player_id = p.player_id
    GROUP BY p.player_id, p.player_name, p.role
)
SELECT
    player_id,
    player_name,
    role,
    total_runs,
    boundary_pct,
    strike_rate,
    CASE
        WHEN total_runs >= 1000 AND strike_rate >= 140 THEN 'Elite Power Anchor'
        WHEN strike_rate >= 145 THEN 'Explosive Finisher'
        WHEN total_runs >= 900 THEN 'Consistent Accumulator'
        ELSE 'Support / Tail'
    END AS batting_archetype
FROM bat_profile
ORDER BY total_runs DESC;

-- Q6: Top bowlers by season
WITH season_bowl AS (
    SELECT
        bw.season_year,
        p.player_id,
        p.player_name,
        t.team_code,
        COUNT(*) AS innings_bowled,
        SUM(bw.balls_bowled) AS total_balls,
        ROUND(SUM(bw.balls_bowled) / 6, 2) AS overs_decimal,
        SUM(bw.runs_conceded) AS total_runs_conceded,
        SUM(bw.wickets_taken) AS total_wickets,
        ROUND(SUM(bw.runs_conceded) / NULLIF(SUM(bw.wickets_taken), 0), 2) AS bowling_average,
        ROUND(SUM(bw.runs_conceded) / NULLIF(SUM(bw.balls_bowled) / 6, 0), 2) AS economy_rate
    FROM fact_bowling_innings bw
    JOIN dim_players p ON bw.player_id = p.player_id
    JOIN dim_teams t ON bw.team_id = t.team_id
    GROUP BY bw.season_year, p.player_id, p.player_name, t.team_code
)
SELECT
    season_year,
    player_id,
    player_name,
    team_code,
    innings_bowled,
    total_wickets,
    total_runs_conceded,
    bowling_average,
    economy_rate,
    CASE
        WHEN economy_rate < 7.5 THEN 'Restrictive (<7.5)'
        WHEN economy_rate <= 9.0 THEN 'Balanced (7.5-9.0)'
        ELSE 'Expensive (>9.0)'
    END AS economy_tier,
    RANK() OVER (PARTITION BY season_year ORDER BY total_wickets DESC, economy_rate ASC) AS wicket_rank
FROM season_bowl
ORDER BY season_year DESC, wicket_rank ASC
FETCH FIRST 24 ROWS ONLY;

-- Q7: Exact verification totals for the 5 benchmark players
SELECT
    p.player_id,
    p.player_name,
    t.team_code,
    COUNT(*) AS innings_played,
    SUM(b.not_out) AS not_outs,
    SUM(CASE WHEN b.not_out = 0 THEN 1 ELSE 0 END) AS dismissals,
    SUM(b.runs_scored) AS total_runs,
    SUM(NVL(b.balls_faced, 0)) AS total_balls_known,
    SUM(b.balls_data_missing_flag) AS missing_balls_innings,
    SUM(b.fours) AS total_fours,
    SUM(b.sixes) AS total_sixes,
    ROUND(
        SUM(b.runs_scored) / NULLIF(SUM(CASE WHEN b.not_out = 0 THEN 1 ELSE 0 END), 0),
        2
    ) AS batting_average,
    ROUND(
        (SUM(CASE WHEN b.balls_faced IS NOT NULL THEN b.runs_scored ELSE 0 END) * 100) /
        NULLIF(SUM(NVL(b.balls_faced, 0)), 0),
        2
    ) AS strike_rate
FROM fact_batting_innings b
JOIN dim_players p ON b.player_id = p.player_id
JOIN dim_teams t ON b.team_id = t.team_id
WHERE p.player_id IN ('PL001', 'PL003', 'PL006', 'PL011', 'PL026')
GROUP BY p.player_id, p.player_name, t.team_code
ORDER BY total_runs DESC;
