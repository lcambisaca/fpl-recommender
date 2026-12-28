# FPL lineup recommender

A project for busy Fantasy Premier League managers deciding who to start next gameweek. The planned recommender uses a manager's existing 15 players and explains suggested lineup changes.

**Current status** · The [exploration notebook](notebooks/FPL_Exploration.ipynb) fetches a live snapshot, checks IDs and missing values, joins clubs and positions, and summarizes points. The ingestion client retries a timeout once. The other packages outline planned work. Training, backtesting and serving are still ahead.

## Run locally

Use Python 3.11 and a notebook editor such as VS Code with the Jupyter extension. From the repository root in PowerShell run

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements-dev.txt
.\.venv\Scripts\python -m pytest -v
```

On macOS or Linux use .venv/bin/python for the last two commands. Select the .venv interpreter as your notebook kernel and run the notebook top to bottom. It makes one GET request to the [FPL snapshot endpoint](https://fantasy.premierleague.com/api/bootstrap-static/). Results change with each refresh. Offline checks cover notebook syntax, saved errors, and the HTTP client including timeout retries and response errors.

## Planned data flow

1. Ingestion saves timestamped snapshots. Feature preparation uses only information available at the forecast cutoff.
2. Training uses completed gameweeks. Batch inference refreshes player forecasts daily.
3. For each manager, the lineup module ranks players by position and compares legal formations. Bench priority is a separate heuristic.
4. Evaluation compares realized points with season-average and recent-form strategies on identical squads. Report prediction error separately from recommendation uplift.

See the [requirements](docs/requirements.md) for scope and assumptions. No measured uplift is claimed.

## Working on a change

Create a branch from main, for example `git switch -c feat/snapshot-ingestion`. Keep exploration in notebooks/, reusable Python in fpl/, offline tests in tests/ and local datasets in data/. Run the tests, inspect the staged diff and open a focused pull request describing the change and its validation.
