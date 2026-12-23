# Vacation Planner

A small CLI + web app to plan and manage vacations, powered by OpenCode agents.

> **New machine / full rebuild guide:** see [`docs/SETUP.md`](docs/SETUP.md) for
> step-by-step instructions (includes how to install and use the agent files).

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

### Agent-powered planning
The **"Plan with vacation-planner agent"** form calls your local OpenCode agent
defined in `~/.pyprojects/.opencode/agents/vacation-planner.md` via:
```powershell
opencode run --agent vacation-planner --format json --auto "<your trip details>"
```
It runs in `~/pyprojects` by default so the agent and its `vacation-flights`,
`vacation-lodging`, and `vacation-activities` subagents are found. Override with
`VACATION_AGENT_DIR` or `VACATION_AGENT_NAME` environment variables.
Generated plans are saved to `~/.vacation_planner/plans/`.

## Development

```powershell
pytest          # run tests
ruff check .    # lint
```