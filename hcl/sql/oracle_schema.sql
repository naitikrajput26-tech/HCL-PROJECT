-- Star Schema DDL for IPL / Cricket Player Performance Dashboard (Oracle 19c/21c+)
-- Key Oracle differences from SQLite:
-- 1. TEXT -> VARCHAR2(n), INTEGER -> NUMBER(n), REAL -> NUMBER(8,2)
-- 2. Calendar dates use DATE type instead of ISO TEXT strings
-- 3. Drop tables safely via PL/SQL EXCEPTION block instead of DROP TABLE IF EXISTS (pre-23c)
-- 4. No PRAGMA foreign_keys needed; constraints are always enforced in Oracle

BEGIN
    FOR t IN (
        SELECT table_name FROM user_tables
        WHERE table_name IN (
            'FACT_BOWLING_INNINGS', 'FACT_BATTING_INNINGS',
            'DIM_MATCHES', 'DIM_PLAYERS', 'DIM_TEAMS', 'DIM_DATE'
        )
    ) LOOP
        EXECUTE IMMEDIATE 'DROP TABLE ' || t.table_name || ' CASCADE CONSTRAINTS PURGE';
    END LOOP;
END;
/

CREATE TABLE dim_date (
    date_key     DATE PRIMARY KEY,
    year         NUMBER(4) NOT NULL CHECK (year >= 2008),
    month_num    NUMBER(2) NOT NULL CHECK (month_num BETWEEN 1 AND 12),
    month_name   VARCHAR2(10) NOT NULL,
    year_month   VARCHAR2(7) NOT NULL,
    day_of_week  VARCHAR2(10) NOT NULL,
    is_weekend   NUMBER(1) NOT NULL CHECK (is_weekend IN (0, 1))
);

CREATE TABLE dim_teams (
    team_id       VARCHAR2(10) PRIMARY KEY,
    team_name     VARCHAR2(60) NOT NULL UNIQUE,
    team_code     VARCHAR2(5)  NOT NULL UNIQUE,
    home_city     VARCHAR2(40) NOT NULL,
    home_stadium  VARCHAR2(80) NOT NULL,
    captain_name  VARCHAR2(60) NOT NULL
);

CREATE TABLE dim_players (
    player_id      VARCHAR2(10) PRIMARY KEY,
    player_name    VARCHAR2(80) NOT NULL,
    team_id        VARCHAR2(10) NOT NULL,
    role           VARCHAR2(20) NOT NULL CHECK (role IN ('Batter', 'Bowler', 'All-Rounder', 'Wicketkeeper')),
    batting_style  VARCHAR2(25) NOT NULL,
    bowling_style  VARCHAR2(30) NOT NULL,
    nationality    VARCHAR2(30) NOT NULL,
    age            NUMBER(3)    NOT NULL CHECK (age BETWEEN 15 AND 55),
    CONSTRAINT fk_player_team FOREIGN KEY (team_id) REFERENCES dim_teams(team_id)
);

CREATE TABLE dim_matches (
    match_id         VARCHAR2(10) PRIMARY KEY,
    season_year      NUMBER(4)    NOT NULL CHECK (season_year >= 2008),
    match_date       DATE         NOT NULL,
    venue            VARCHAR2(80) NOT NULL,
    city             VARCHAR2(40) NOT NULL,
    team1_id         VARCHAR2(10) NOT NULL,
    team2_id         VARCHAR2(10) NOT NULL,
    toss_winner_id   VARCHAR2(10) NOT NULL,
    toss_decision    VARCHAR2(10) NOT NULL CHECK (toss_decision IN ('Bat', 'Field')),
    winner_team_id   VARCHAR2(10) NOT NULL,
    win_margin_type  VARCHAR2(10) NOT NULL CHECK (win_margin_type IN ('Runs', 'Wickets')),
    win_margin       NUMBER(4)    NOT NULL CHECK (win_margin > 0),
    CONSTRAINT chk_distinct_teams CHECK (team1_id <> team2_id),
    CONSTRAINT fk_match_date      FOREIGN KEY (match_date)     REFERENCES dim_date(date_key),
    CONSTRAINT fk_match_t1        FOREIGN KEY (team1_id)       REFERENCES dim_teams(team_id),
    CONSTRAINT fk_match_t2        FOREIGN KEY (team2_id)       REFERENCES dim_teams(team_id),
    CONSTRAINT fk_match_toss      FOREIGN KEY (toss_winner_id) REFERENCES dim_teams(team_id),
    CONSTRAINT fk_match_winner    FOREIGN KEY (winner_team_id) REFERENCES dim_teams(team_id)
);

CREATE TABLE fact_batting_innings (
    batting_id              VARCHAR2(12) PRIMARY KEY,
    match_id                VARCHAR2(10) NOT NULL,
    season_year             NUMBER(4)    NOT NULL CHECK (season_year >= 2008),
    player_id               VARCHAR2(10) NOT NULL,
    team_id                 VARCHAR2(10) NOT NULL,
    opponent_team_id        VARCHAR2(10) NOT NULL,
    innings_no              NUMBER(1)    NOT NULL CHECK (innings_no IN (1, 2)),
    batting_position        NUMBER(2)    NOT NULL CHECK (batting_position BETWEEN 1 AND 11),
    runs_scored             NUMBER(4)    NOT NULL CHECK (runs_scored >= 0),
    balls_faced             NUMBER(4)    CHECK (balls_faced IS NULL OR balls_faced >= 0),
    fours                   NUMBER(3)    NOT NULL CHECK (fours >= 0),
    sixes                   NUMBER(3)    NOT NULL CHECK (sixes >= 0),
    not_out                 NUMBER(1)    NOT NULL CHECK (not_out IN (0, 1)),
    dismissal_type          VARCHAR2(20) NOT NULL,
    balls_data_missing_flag NUMBER(1)    NOT NULL CHECK (balls_data_missing_flag IN (0, 1)),
    boundary_runs           NUMBER(4)    NOT NULL CHECK (boundary_runs >= 0),
    strike_rate             NUMBER(6,2),
    CONSTRAINT uq_bat_nat_key  UNIQUE (match_id, player_id, innings_no),
    CONSTRAINT fk_bat_match    FOREIGN KEY (match_id)         REFERENCES dim_matches(match_id),
    CONSTRAINT fk_bat_player   FOREIGN KEY (player_id)        REFERENCES dim_players(player_id),
    CONSTRAINT fk_bat_team     FOREIGN KEY (team_id)          REFERENCES dim_teams(team_id),
    CONSTRAINT fk_bat_opp      FOREIGN KEY (opponent_team_id) REFERENCES dim_teams(team_id)
);

CREATE TABLE fact_bowling_innings (
    bowling_id              VARCHAR2(12) PRIMARY KEY,
    match_id                VARCHAR2(10) NOT NULL,
    season_year             NUMBER(4)    NOT NULL CHECK (season_year >= 2008),
    player_id               VARCHAR2(10) NOT NULL,
    team_id                 VARCHAR2(10) NOT NULL,
    opponent_team_id        VARCHAR2(10) NOT NULL,
    innings_no              NUMBER(1)    NOT NULL CHECK (innings_no IN (1, 2)),
    overs_bowled            NUMBER(4,1)  NOT NULL CHECK (overs_bowled > 0),
    balls_bowled            NUMBER(3)    NOT NULL CHECK (balls_bowled > 0),
    maidens                 NUMBER(2)    NOT NULL CHECK (maidens >= 0),
    runs_conceded           NUMBER(4)    NOT NULL CHECK (runs_conceded >= 0),
    wickets_taken           NUMBER(2)    NOT NULL CHECK (wickets_taken BETWEEN 0 AND 10),
    wides                   NUMBER(2)    NOT NULL CHECK (wides >= 0),
    no_balls                NUMBER(2)    NOT NULL CHECK (no_balls >= 0),
    balls_data_missing_flag NUMBER(1)    NOT NULL CHECK (balls_data_missing_flag IN (0, 1)),
    economy_rate            NUMBER(5,2),
    CONSTRAINT uq_bwl_nat_key  UNIQUE (match_id, player_id, innings_no),
    CONSTRAINT fk_bwl_match    FOREIGN KEY (match_id)         REFERENCES dim_matches(match_id),
    CONSTRAINT fk_bwl_player   FOREIGN KEY (player_id)        REFERENCES dim_players(player_id),
    CONSTRAINT fk_bwl_team     FOREIGN KEY (team_id)          REFERENCES dim_teams(team_id),
    CONSTRAINT fk_bwl_opp      FOREIGN KEY (opponent_team_id) REFERENCES dim_teams(team_id)
);
