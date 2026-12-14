-- Star Schema DDL for IPL / Cricket Player Performance Dashboard (SQLite)
-- Enables foreign key enforcement in SQLite
PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS fact_bowling_innings;
DROP TABLE IF EXISTS fact_batting_innings;
DROP TABLE IF EXISTS dim_matches;
DROP TABLE IF EXISTS dim_players;
DROP TABLE IF EXISTS dim_teams;
DROP TABLE IF EXISTS dim_date;

CREATE TABLE dim_date (
    date_key     TEXT PRIMARY KEY,
    year         INTEGER NOT NULL CHECK (year >= 2008),
    month_num    INTEGER NOT NULL CHECK (month_num BETWEEN 1 AND 12),
    month_name   TEXT NOT NULL,
    year_month   TEXT NOT NULL,
    day_of_week  TEXT NOT NULL,
    is_weekend   INTEGER NOT NULL CHECK (is_weekend IN (0, 1))
);

CREATE TABLE dim_teams (
    team_id       TEXT PRIMARY KEY,
    team_name     TEXT NOT NULL UNIQUE,
    team_code     TEXT NOT NULL UNIQUE,
    home_city     TEXT NOT NULL,
    home_stadium  TEXT NOT NULL,
    captain_name  TEXT NOT NULL
);

CREATE TABLE dim_players (
    player_id      TEXT PRIMARY KEY,
    player_name    TEXT NOT NULL,
    team_id        TEXT NOT NULL,
    role           TEXT NOT NULL CHECK (role IN ('Batter', 'Bowler', 'All-Rounder', 'Wicketkeeper')),
    batting_style  TEXT NOT NULL,
    bowling_style  TEXT NOT NULL,
    nationality    TEXT NOT NULL,
    age            INTEGER NOT NULL CHECK (age BETWEEN 15 AND 55),
    FOREIGN KEY (team_id) REFERENCES dim_teams(team_id)
);

CREATE TABLE dim_matches (
    match_id         TEXT PRIMARY KEY,
    season_year      INTEGER NOT NULL CHECK (season_year >= 2008),
    match_date       TEXT NOT NULL,
    venue            TEXT NOT NULL,
    city             TEXT NOT NULL,
    team1_id         TEXT NOT NULL,
    team2_id         TEXT NOT NULL,
    toss_winner_id   TEXT NOT NULL,
    toss_decision    TEXT NOT NULL CHECK (toss_decision IN ('Bat', 'Field')),
    winner_team_id   TEXT NOT NULL,
    win_margin_type  TEXT NOT NULL CHECK (win_margin_type IN ('Runs', 'Wickets')),
    win_margin       INTEGER NOT NULL CHECK (win_margin > 0),
    CHECK (team1_id <> team2_id),
    FOREIGN KEY (match_date) REFERENCES dim_date(date_key),
    FOREIGN KEY (team1_id) REFERENCES dim_teams(team_id),
    FOREIGN KEY (team2_id) REFERENCES dim_teams(team_id),
    FOREIGN KEY (toss_winner_id) REFERENCES dim_teams(team_id),
    FOREIGN KEY (winner_team_id) REFERENCES dim_teams(team_id)
);

CREATE TABLE fact_batting_innings (
    batting_id              TEXT PRIMARY KEY,
    match_id                TEXT NOT NULL,
    season_year             INTEGER NOT NULL CHECK (season_year >= 2008),
    player_id               TEXT NOT NULL,
    team_id                 TEXT NOT NULL,
    opponent_team_id        TEXT NOT NULL,
    innings_no              INTEGER NOT NULL CHECK (innings_no IN (1, 2)),
    batting_position        INTEGER NOT NULL CHECK (batting_position BETWEEN 1 AND 11),
    runs_scored             INTEGER NOT NULL CHECK (runs_scored >= 0),
    balls_faced             INTEGER CHECK (balls_faced IS NULL OR balls_faced >= 0),
    fours                   INTEGER NOT NULL CHECK (fours >= 0),
    sixes                   INTEGER NOT NULL CHECK (sixes >= 0),
    not_out                 INTEGER NOT NULL CHECK (not_out IN (0, 1)),
    dismissal_type          TEXT NOT NULL,
    balls_data_missing_flag INTEGER NOT NULL CHECK (balls_data_missing_flag IN (0, 1)),
    boundary_runs           INTEGER NOT NULL CHECK (boundary_runs >= 0),
    strike_rate             REAL,
    UNIQUE (match_id, player_id, innings_no),
    FOREIGN KEY (match_id) REFERENCES dim_matches(match_id),
    FOREIGN KEY (player_id) REFERENCES dim_players(player_id),
    FOREIGN KEY (team_id) REFERENCES dim_teams(team_id),
    FOREIGN KEY (opponent_team_id) REFERENCES dim_teams(team_id)
);

CREATE TABLE fact_bowling_innings (
    bowling_id              TEXT PRIMARY KEY,
    match_id                TEXT NOT NULL,
    season_year             INTEGER NOT NULL CHECK (season_year >= 2008),
    player_id               TEXT NOT NULL,
    team_id                 TEXT NOT NULL,
    opponent_team_id        TEXT NOT NULL,
    innings_no              INTEGER NOT NULL CHECK (innings_no IN (1, 2)),
    overs_bowled            REAL NOT NULL CHECK (overs_bowled > 0),
    balls_bowled            INTEGER NOT NULL CHECK (balls_bowled > 0),
    maidens                 INTEGER NOT NULL CHECK (maidens >= 0),
    runs_conceded           INTEGER NOT NULL CHECK (runs_conceded >= 0),
    wickets_taken           INTEGER NOT NULL CHECK (wickets_taken >= 0 AND wickets_taken <= 10),
    wides                   INTEGER NOT NULL CHECK (wides >= 0),
    no_balls                INTEGER NOT NULL CHECK (no_balls >= 0),
    balls_data_missing_flag INTEGER NOT NULL CHECK (balls_data_missing_flag IN (0, 1)),
    economy_rate            REAL,
    UNIQUE (match_id, player_id, innings_no),
    FOREIGN KEY (match_id) REFERENCES dim_matches(match_id),
    FOREIGN KEY (player_id) REFERENCES dim_players(player_id),
    FOREIGN KEY (team_id) REFERENCES dim_teams(team_id),
    FOREIGN KEY (opponent_team_id) REFERENCES dim_teams(team_id)
);
