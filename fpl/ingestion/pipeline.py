from datetime import datetime, timezone
from fpl.ingestion.client import fetch_data
from fpl.ingestion.database import get_connection
from fpl.ingestion.loaders import (
    load_players,
    load_player_snapshots,
    get_next_gameweek_id,
    load_gameweeks,
    load_teams,
    load_positions
)
from fpl.ingestion.validation import validate_bootstrap_data


def run_ingestion() -> None:
    """Fetch and persist a complete FPL bootstrap snapshot."""
    fetched_data = fetch_data("https://fantasy.premierleague.com/api/bootstrap-static/")
    observed_at = datetime.now(timezone.utc)
    validate_bootstrap_data(fetched_data)

    players = fetched_data["elements"]
    teams = fetched_data["teams"]
    positions = fetched_data["element_types"]
    events = fetched_data["events"]
    gameweek_id = get_next_gameweek_id(events)

    with get_connection() as connection:
        with connection.cursor() as cursor:
            load_positions(cursor,positions)
            load_teams(cursor,teams)
            load_gameweeks(cursor,events)
            load_players(cursor,players)
            load_player_snapshots(cursor,players,observed_at,gameweek_id)
