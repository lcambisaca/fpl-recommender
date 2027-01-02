-- FPL position rules from element_types
CREATE TABLE IF NOT EXISTS positions (
    position_id INTEGER PRIMARY KEY,
    position_name TEXT NOT NULL,
    short_name VARCHAR(3) NOT NULL UNIQUE,
    squad_select INTEGER NOT NULL CHECK (squad_select > 0),
    squad_min_play INTEGER NOT NULL CHECK (squad_min_play > 0),
    squad_max_play INTEGER NOT NULL CHECK (squad_max_play > 0),

    CHECK (squad_min_play <= squad_max_play AND squad_max_play <= squad_select )
);

CREATE TABLE IF NOT EXISTS teams (
    team_id INTEGER PRIMARY KEY,
    team_name TEXT NOT NULL UNIQUE,
    short_name VARCHAR(3) NOT NULL UNIQUE
);


CREATE TABLE IF NOT EXISTS players (
    player_id INTEGER PRIMARY KEY,
    first_name TEXT NOT NULL,
    second_name TEXT NOT NULL,
    web_name TEXT NOT NULL,
    birth_date DATE
);

CREATE TABLE IF NOT EXISTS gameweeks (
    gameweek_id INTEGER PRIMARY KEY,
    deadline_time TIMESTAMPTZ NOT NULL,
    finished BOOLEAN NOT NULL
);

CREATE TABLE IF NOT EXISTS player_snapshots(
    player_id INTEGER REFERENCES players(player_id),
    observed_at TIMESTAMPTZ NOT NULL,
    team_id INTEGER NOT NULL REFERENCES teams(team_id),
    position_id INTEGER NOT NULL REFERENCES positions(position_id),
    gameweek_id INTEGER REFERENCES gameweeks(gameweek_id),
    now_cost INTEGER NOT NULL CHECK(now_cost > 0),
    total_points INTEGER NOT NULL,
    form NUMERIC,
    minutes INTEGER NOT NULL CHECK(minutes >= 0),
    goals_scored INTEGER NOT NULL CHECK(goals_scored >= 0),
    assists INTEGER NOT NULL CHECK(assists >= 0),
    expected_goals NUMERIC CHECK(expected_goals >= 0),
    selected_by_percent NUMERIC CHECK (selected_by_percent BETWEEN 0 AND 100),
    chance_of_playing_next_round INTEGER CHECK(chance_of_playing_next_round BETWEEN 0 AND 100),
    PRIMARY KEY (player_id, observed_at)
);
