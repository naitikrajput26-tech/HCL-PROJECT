-- Analytical Views for Power BI & Reporting (Oracle SQL)

CREATE OR REPLACE VIEW vw_player_batting_season AS
SELECT
    b.season_year,
    p.player_id,
    p.player_name,
    t.team_id,
    t.team_name,
    t.team_code,
    p.role,
    COUNT(*) AS innings_played,
    SUM(b.not_out) AS not_outs,
    SUM(CASE WHEN b.not_out = 0 THEN 1 ELSE 0 END) AS dismissals,
    SUM(b.runs_scored) AS total_runs,
    MAX(b.runs_scored) AS highest_score,
    SUM(b.fours) AS total_fours,
    SUM(b.sixes) AS total_sixes,
    SUM(b.boundary_runs) AS total_boundary_runs,
    SUM(NVL(b.balls_faced, 0)) AS total_balls_known,
    ROUND(
        SUM(b.runs_scored) / NULLIF(SUM(CASE WHEN b.not_out = 0 THEN 1 ELSE 0 END), 0),
        2
    ) AS batting_average,
    ROUND(
        (SUM(CASE WHEN b.balls_faced IS NOT NULL THEN b.runs_scored ELSE 0 END) * 100) /
        NULLIF(SUM(NVL(b.balls_faced, 0)), 0),
        2
    ) AS strike_rate,
    RANK() OVER (PARTITION BY b.season_year ORDER BY SUM(b.runs_scored) DESC) AS season_run_rank,
    DENSE_RANK() OVER (PARTITION BY b.season_year ORDER BY SUM(b.runs_scored) DESC) AS season_run_dense_rank
FROM fact_batting_innings b
JOIN dim_players p ON b.player_id = p.player_id
JOIN dim_teams t ON b.team_id = t.team_id
GROUP BY b.season_year, p.player_id, p.player_name, t.team_id, t.team_name, t.team_code, p.role;

CREATE OR REPLACE VIEW vw_player_bowling_season AS
SELECT
    bw.season_year,
    p.player_id,
    p.player_name,
    t.team_id,
    t.team_name,
    t.team_code,
    COUNT(*) AS innings_bowled,
    SUM(bw.balls_bowled) AS total_balls_bowled,
    ROUND(SUM(bw.balls_bowled) / 6, 2) AS overs_decimal,
    SUM(bw.maidens) AS total_maidens,
    SUM(bw.runs_conceded) AS total_runs_conceded,
    SUM(bw.wickets_taken) AS total_wickets,
    ROUND(SUM(bw.runs_conceded) / NULLIF(SUM(bw.wickets_taken), 0), 2) AS bowling_average,
    ROUND(SUM(bw.runs_conceded) / NULLIF(SUM(bw.balls_bowled) / 6, 0), 2) AS economy_rate,
    RANK() OVER (PARTITION BY bw.season_year ORDER BY SUM(bw.wickets_taken) DESC,
                 SUM(bw.runs_conceded) / NULLIF(SUM(bw.balls_bowled) / 6, 0) ASC) AS season_wicket_rank
FROM fact_bowling_innings bw
JOIN dim_players p ON bw.player_id = p.player_id
JOIN dim_teams t ON bw.team_id = t.team_id
GROUP BY bw.season_year, p.player_id, p.player_name, t.team_id, t.team_name, t.team_code;

CREATE OR REPLACE VIEW vw_player_career_summary AS
SELECT
    p.player_id,
    p.player_name,
    t.team_code,
    p.role,
    p.nationality,
    NVL(bat.innings_played, 0) AS bat_innings,
    NVL(bat.total_runs, 0) AS career_runs,
    bat.batting_average,
    bat.strike_rate,
    NVL(bwl.total_wickets, 0) AS career_wickets,
    bwl.economy_rate
FROM dim_players p
JOIN dim_teams t ON p.team_id = t.team_id
LEFT JOIN (
    SELECT
        player_id,
        COUNT(*) AS innings_played,
        SUM(runs_scored) AS total_runs,
        ROUND(SUM(runs_scored) / NULLIF(SUM(CASE WHEN not_out = 0 THEN 1 ELSE 0 END), 0), 2) AS batting_average,
        ROUND((SUM(CASE WHEN balls_faced IS NOT NULL THEN runs_scored ELSE 0 END) * 100) /
              NULLIF(SUM(NVL(balls_faced, 0)), 0), 2) AS strike_rate
    FROM fact_batting_innings
    GROUP BY player_id
) bat ON p.player_id = bat.player_id
LEFT JOIN (
    SELECT
        player_id,
        SUM(wickets_taken) AS total_wickets,
        ROUND(SUM(runs_conceded) / NULLIF(SUM(balls_bowled) / 6, 0), 2) AS economy_rate
    FROM fact_bowling_innings
    GROUP BY player_id
) bwl ON p.player_id = bwl.player_id;
