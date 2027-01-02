from datetime import datetime

def load_positions(cursor, positions: list[dict]) -> None:
    """Insert or update FPL position records."""

    position_list = []

    for position in positions:
        position_list.append((
            position["id"],
            position["singular_name"],
            position["plural_name_short"],
            position["squad_select"],
            position["squad_min_play"],
            position["squad_max_play"]
        ))

    cursor.executemany(
        """
        INSERT INTO positions (
            position_id,
            position_name,
            short_name,
            squad_select,
            squad_min_play,
            squad_max_play
        )
        VALUES (%s, %s, %s, %s, %s, %s)

        ON CONFLICT (position_id)
        DO UPDATE SET
            position_name = EXCLUDED.position_name,
            short_name = EXCLUDED.short_name,
            squad_select = EXCLUDED.squad_select,
            squad_min_play = EXCLUDED.squad_min_play,
            squad_max_play = EXCLUDED.squad_max_play

        """,
        position_list
    )

def load_teams(cursor, teams: list[dict]) -> None:
    """Insert or update FPL team records."""

    teams_list = []

    for team in teams:
        teams_list.append((
            team["id"],
            team["name"],
            team["short_name"]
        ))

    cursor.executemany(
        """
        INSERT INTO teams (
            team_id,
            team_name,
            short_name
        )
        VALUES (%s, %s, %s)

        ON CONFLICT (team_id)
        DO UPDATE SET
            team_name = EXCLUDED.team_name,
            short_name = EXCLUDED.short_name

        """,
        teams_list
    )


def load_gameweeks(cursor, gameweeks: list[dict]) -> None:
    """Insert or update FPL gameweek records."""

    gameweek_list = []
    for gameweek in gameweeks:
        gameweek_list.append((
            gameweek["id"],
            gameweek["deadline_time"],
            gameweek["finished"]
        ))

    cursor.executemany(
        """
        INSERT INTO gameweeks (
            gameweek_id,
            deadline_time,
            finished
        )
        VALUES (%s, %s, %s)

        ON CONFLICT (gameweek_id)
        DO UPDATE SET
            deadline_time = EXCLUDED.deadline_time,
            finished = EXCLUDED.finished

        """,
        gameweek_list
    )


def load_players(cursor, players: list[dict]) -> None:
    """Insert or update FPL player records."""

    player_list = []
    for player in players:
        player_list.append((
            player["id"],
            player["first_name"],
            player["second_name"],
            player["web_name"],
            player["birth_date"],
        ))

    cursor.executemany(
        """
        INSERT INTO players (
            player_id,
            first_name,
            second_name,
            web_name,
            birth_date
        )
        VALUES (%s, %s, %s, %s, %s)

        ON CONFLICT (player_id)
        DO UPDATE SET
            first_name = EXCLUDED.first_name,
            second_name = EXCLUDED.second_name,
            web_name = EXCLUDED.web_name,
            birth_date = EXCLUDED.birth_date

        """,
        player_list
    )

def load_player_snapshots(cursor, players: list[dict], observed_at: datetime, gameweek_id: int | None) -> None:
    """Insert FPL player snapshot records."""

    player_snapshot_list = []
    for player in players:
        player_snapshot_list.append((
            player["id"],
            observed_at,
            player["team"],
            player["element_type"],
            gameweek_id,
            player["now_cost"],
            player["total_points"],
            player["form"],
            player["minutes"],
            player["goals_scored"],
            player["assists"],
            player["expected_goals"],
            player["selected_by_percent"],
            player["chance_of_playing_next_round"]
        ))

    cursor.executemany(
        """
        INSERT INTO player_snapshots (
            player_id,
            observed_at,
            team_id,
            position_id,
            gameweek_id,
            now_cost,
            total_points,
            form,
            minutes,
            goals_scored,
            assists,
            expected_goals,
            selected_by_percent,
            chance_of_playing_next_round
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)

        ON CONFLICT (player_id, observed_at)
        DO NOTHING

        """,

        player_snapshot_list
    )

def get_next_gameweek_id(events: list[dict]) -> int | None:
    """Return the upcoming gameweek ID, if available."""
    for event in events:
        if event["is_next"]:
            return event["id"]
    return None
