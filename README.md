# FPL lineup recommender

A project for busy Fantasy Premier League managers deciding who to start next gameweek. The planned recommender uses a manager's existing 15 players and explains suggested lineup changes.

**Current status** — The ingestion pipeline stores timestamped player observations in PostgreSQL. The [exploration notebook](notebooks/FPL_Exploration.ipynb) can also inspect the live feed independently. Historical season imports, training, backtesting and serving are still ahead.

## Run locally

Use Python 3.11 and Docker with Compose. Run these commands from the repository root in PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements-dev.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Set `POSTGRES_PASSWORD` in the ignored `.env` file before starting PostgreSQL for the first time. Use a private local password. Compose creates the `fpl` database and user in a persistent volume. Changing the file later does not reset an existing database password.

```powershell
docker compose up -d db
docker compose ps
```

Once the database reports healthy, initialize a fresh database with [the current schema](sql/001_initial_schema.sql). The script under `sql/legacy/` only upgrades an earlier local prototype. Skip it on new installations.

```powershell
Get-Content -Raw sql/001_initial_schema.sql | docker compose exec -T db psql -v ON_ERROR_STOP=1 -U fpl -d fpl
.\.venv\Scripts\python -c "from fpl.ingestion.pipeline import run_ingestion; run_ingestion()"
docker compose exec -T db psql -U fpl -d fpl -c "SELECT observed_at, count(*) AS players FROM player_snapshots GROUP BY observed_at ORDER BY observed_at DESC LIMIT 5"
```

Each invocation fetches one [FPL bootstrap response](https://fantasy.premierleague.com/api/bootstrap-static/) and writes to the local database. The last command shows the five most recent observation times and the number of players in each. Use `docker compose stop db` to stop PostgreSQL while retaining the data.

On macOS or Linux use `.venv/bin/python`, copy the example with `cp -n .env.example .env`, and replace `Get-Content -Raw` with `cat`. The Python client defaults to `127.0.0.1:5433`, mapped to port 5432 inside the container.

## How ingestion works

The HTTP client retries a timeout once. The pipeline records one UTC timestamp per response and requires four nonempty lists before opening a database connection.

| API list | Destination | Behavior on repeat loads |
|---|---|---|
| `element_types` | `positions` | Update rules by position ID |
| `teams` | `teams` | Update names by team ID |
| `events` | `gameweeks` | Update deadlines and completion flags by gameweek ID |
| `elements` | `players` | Update identity fields by player ID |
| `elements` | `player_snapshots` | Keep the first row for each player ID and observation time |

All five writes share a transaction. If a loader fails, PostgreSQL rolls back the batch. Replaying the same observation time avoids duplicate snapshots. A new fetch receives a new timestamp even if the statistics are unchanged. The upcoming gameweek comes from `is_next` and may be null. Prices retain the API units, so `now_cost = 115` means £11.5 million.

The schema currently assumes a single season. Importing multiple seasons requires season-aware IDs to prevent collisions. Live snapshots alone cannot reconstruct what managers knew before past deadlines.

## Tests

```powershell
.\.venv\Scripts\python -m pytest -q
```

The integration tests use a fictional API response and temporary tables in a real PostgreSQL session. They check row counts, shared timestamps, rollback, replay and historical points. To run the offline checks without PostgreSQL, add `--ignore=tests/test_ingestion.py`.

## Planned data flow

1. Ingestion saves timestamped snapshots. Feature preparation uses only information available at the forecast cutoff.
2. Training uses completed gameweeks. Batch inference refreshes player forecasts daily.
3. For each manager, the lineup module ranks players by position and compares legal formations. Bench priority is a separate heuristic.
4. Evaluation compares realized points with season-average and recent-form strategies on identical squads. Report prediction error separately from recommendation uplift.

See the [requirements](docs/requirements.md) for scope and assumptions. No measured uplift is claimed.

## Working on a change

Create a branch from main, for example `git switch -c feat/snapshot-ingestion`. Keep exploration in notebooks/, reusable Python in fpl/, tests in tests/ and local datasets in data/. Run the tests, inspect the staged diff and open a focused pull request describing the change and its validation.
