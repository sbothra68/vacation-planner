# Vacation Planner

A small CLI tool to plan and manage your vacations.

## Setup

```powershell
cd vacation-planner
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
```

## Usage

```powershell
# Add a trip
vacation add Paris --start 2026-07-01 --end 2026-07-10 --budget 1500

# List trips
vacation list

# Clear everything
vacation clear
```

Trips are stored in `~/.vacation_planner/trips.json`.

## Web UI

```powershell
vacation-web
```
Or directly:
```powershell
streamlit run src\vacation_planner\app.py
```
Then open **http://localhost:8501** in your browser. The web UI shares the same data file as the CLI.

## Development

```powershell
pytest          # run tests
ruff check .    # lint
```