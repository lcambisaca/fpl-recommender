from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

import pytest
from psycopg import sql
from psycopg.errors import CheckViolation

from fpl.ingestion import pipeline
from fpl.ingestion.database import get_connection


EXPECTED_COUNTS = {
    "positions": 2,
    "teams": 2,
    "gameweeks": 1,
    "players": 2,
    "player_snapshots": 2,
}


@pytest.fixture
def sample_data():
    """A fictional bootstrap response with one goalkeeper and one defender."""
    return {
        "elements": [
            {
                "id": 101,
                "first_name": "Theo",
                "second_name": "Marsh",
                "web_name": "Marsh",
                "birth_date": "1998-04-12",
                "team": 10,
                "element_type": 1,
                "now_cost": 45,
                "total_points": 39,
                "form": "4.2",
                "minutes": 810,
                "goals_scored": 0,
                "assists": 0,
                "expected_goals": "0.00",
                "selected_by_percent": "7.4",
                "chance_of_playing_next_round": None,
            },
            {
                "id": 102,
                "first_name": "Nico",
                "second_name": "Vale",
                "web_name": "Vale",
                "birth_date": "2001-10-23",
                "team": 20,
                "element_type": 2,
                "now_cost": 52,
                "total_points": 44,
                "form": "5.0",
                "minutes": 720,
                "goals_scored": 1,
                "assists": 2,
                "expected_goals": "0.87",
                "selected_by_percent": "12.3",
                "chance_of_playing_next_round": 75,
            },
        ],
        "teams": [
            {"id": 10, "name": "Northbank FC", "short_name": "NBF"},
            {"id": 20, "name": "Westbridge United", "short_name": "WBU"},
        ],
        "events": [
            {
                "id": 10,
                "deadline_time": "2026-10-31T11:00:00Z",
                "finished": False,
                "is_next": True,
            }
        ],
        "element_types": [
            {
                "id": 1,
                "singular_name": "Goalkeeper",
                "plural_name_short": "GKP",
                "squad_select": 2,
                "squad_min_play": 1,
                "squad_max_play": 1,
            },
            {
                "id": 2,
                "singular_name": "Defender",
                "plural_name_short": "DEF",
                "squad_select": 5,
                "squad_min_play": 3,
                "squad_max_play": 5,
            },
        ],
    }


@pytest.fixture
def ingestion_db(monkeypatch, sample_data):
    """Run ingestion against temporary tables and keep the session open for checks."""
    schema = Path(__file__).resolve().parents[1] / "sql" / "001_initial_schema.sql"
    with get_connection() as db:
        db.autocommit = True
        db.execute("SET search_path TO pg_temp")
        db.execute(schema.read_text(encoding="utf-8-sig"))
        monkeypatch.setattr(pipeline, "fetch_data", lambda url: sample_data)

        # Give each pipeline call a real transaction without closing the test session.
        @contextmanager
        def test_connection():
            with db.transaction():
                yield db

        monkeypatch.setattr(pipeline, "get_connection", test_connection)
        yield db


def assert_table_counts(connection, expected_counts: dict) -> None:
    """Assert that the counts of rows in each table match the expected counts."""
    with connection.cursor() as cursor:
        for table, expected_count in expected_counts.items():
            query = sql.SQL("SELECT COUNT(*) FROM {}").format(sql.Identifier(table))
            cursor.execute(query)
            actual_count = cursor.fetchone()[0]
            assert actual_count == expected_count, f"Table {table} has {actual_count} rows, expected {expected_count}."


def test_successful_ingestion(ingestion_db):
    pipeline.run_ingestion()
    assert_table_counts(ingestion_db, EXPECTED_COUNTS)

    with ingestion_db.cursor() as cursor:
        query = sql.SQL("SELECT COUNT(DISTINCT observed_at) FROM {}").format(
            sql.Identifier("player_snapshots")
        )
        cursor.execute(query)
        actual_count = cursor.fetchone()[0]
        assert actual_count == 1


def test_ingestion_rollback(ingestion_db, sample_data):

    sample_data["elements"][1]["now_cost"] = -50

    with pytest.raises(CheckViolation):
        pipeline.run_ingestion()

    expected_counts = {
        "positions": 0,
        "teams": 0,
        "gameweeks": 0,
        "players": 0,
        "player_snapshots": 0,
    }

    assert_table_counts(ingestion_db, expected_counts)


def test_ingestion_idempotency(ingestion_db):
    """Replaying the same observation leaves the stored snapshots unchanged."""
    fixed_time = datetime(2026, 10, 15, 12, tzinfo=timezone.utc)
    query = "SELECT * FROM player_snapshots ORDER BY player_id, observed_at"

    with patch.object(pipeline, "datetime") as clock:
        clock.now.return_value = fixed_time
        pipeline.run_ingestion()
        original = ingestion_db.execute(query).fetchall()
        pipeline.run_ingestion()

    assert_table_counts(ingestion_db, EXPECTED_COUNTS)
    assert ingestion_db.execute(query).fetchall() == original


def test_ingestion_preserves_history(ingestion_db, sample_data):
    """A later observation preserves the points recorded at the earlier time."""
    first_time = datetime(2026, 10, 15, 12, tzinfo=timezone.utc)
    second_time = first_time + timedelta(days=1)
    player = sample_data["elements"][0]
    original_points = player["total_points"]

    with patch.object(pipeline, "datetime") as clock:
        clock.now.side_effect = [first_time, second_time]
        pipeline.run_ingestion()
        player["total_points"] += 6
        pipeline.run_ingestion()

    assert_table_counts(ingestion_db, {**EXPECTED_COUNTS, "player_snapshots": 4})
    history = ingestion_db.execute(
        """
        SELECT observed_at, total_points
        FROM player_snapshots
        WHERE player_id = %s
        ORDER BY observed_at
        """,
        (player["id"],),
    ).fetchall()
    assert history == [(first_time, original_points), (second_time, original_points + 6)]
