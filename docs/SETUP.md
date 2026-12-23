# Vacation Planner — Setup & Rebuild Guide

This document explains how to recreate and run this project on a new machine
from the files in this repository.

## What's in this repo

```
vacation-planner/
├── .opencode/agents/           # OpenCode agent definitions (the "brains")
│   ├── vacation-planner.md     # primary coordinator agent
│   ├── vacation-flights.md     # subagent: flight search
│   ├── vacation-lodging.md     # subagent: lodging search
│   └── vacation-activities.md  # subagent: activities search
├── src/vacation_planner/       # Python app
│   ├── agent.py                # calls `opencode run --agent vacation-planner`
│   ├── app.py                  # Streamlit web UI
│   ├── cli.py                  # CLI (vacation add/list/clear)
│   ├── models.py               # Trip data model
│   └── storage.py              # JSON persistence (~/.vacation_planner/)
├── tests/                      # pytest tests
├── docs/SETUP.md               # this file
├── pyproject.toml
└── README.md
```

**How it works:** the web UI collects trip details and invokes the OpenCode
agent `vacation-planner` (via `opencode run --agent vacation-planner --format json`).
That coordinator agent delegates in parallel to the three specialist subagents
(flights, lodging, activities), then synthesizes a full plan with options,
estimated costs, and a day-by-day itinerary. The plan is shown in the browser
and saved to `~/.vacation_planner/plans/`.

## Prerequisites (install on the new machine)

1. **Git** — https://git-scm.com/
2. **Python 3.10+** — https://www.python.org/ (3.11+ recommended)
3. **OpenCode** — the AI coding agent runtime that runs the agents  
   Install (Windows, PowerShell):
   ```powershell
   winget install --id Anomaly.OpenCode -e
   ```
   Or see https://opencode.ai/docs for other platforms.
4. **A model provider for OpenCode** — the agents need an LLM.
   - Local (free, slower): install [Ollama](https://ollama.com), pull a model, e.g.
     ```powershell
     ollama pull qwen2.5:14b
     ```
   - Cloud (faster, needs API key): configure any provider OpenCode supports.

Verify:
```powershell
git --version
python --version
opencode --version
```

## 1. Get the code

```powershell
git clone https://github.com/sbothra68/vacation-planner.git
cd vacation-planner
```

## 2. Install the agent definitions

OpenCode discovers project agents from `.opencode/agents/` in the working
directory (or a parent). This repo already includes them.

**Option A (recommended):** run OpenCode from inside this repo — the agents are
picked up automatically because `.opencode/agents/` is already here.

**Option B (global):** copy them to your global OpenCode config so they work
from any folder:
```powershell
# Windows (PowerShell)
$dest = "$env:USERPROFILE\.config\opencode\agents"
New-Item -ItemType Directory -Force -Path $dest | Out-Null
Copy-Item .opencode\agents\vacation-*.md $dest
```
```bash
# macOS / Linux
mkdir -p ~/.config/opencode/agents
cp .opencode/agents/vacation-*.md ~/.config/opencode/agents/
```

Confirm OpenCode sees the agent:
```powershell
opencode run --agent vacation-planner "Say hello in one word."
```

## 3. Configure the model

Create/edit your global OpenCode config:

- Windows: `C:\Users\<you>\.config\opencode\opencode.jsonc`
- macOS/Linux: `~/.config/opencode/opencode.jsonc`

Example (local Ollama model):
```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "model": "ollama/qwen2.5:14b"
}
```

OpenCode reloads config automatically — no restart needed.

> **Note on model quality/speed:** the planner coordinates 3 subagents in
> parallel. Small local models work but can be slow (several minutes) and may
> produce less detailed results. A stronger cloud model gives faster, richer
> plans.

## 4. Set up the Python environment

```powershell
python -m venv .venv

# Windows
.venv\Scripts\activate
# macOS/Linux
# source .venv/bin/activate

pip install -e ".[dev,web]"
```

This installs the `vacation` CLI, the `vacation-web` command, Streamlit, and
dev tools (pytest/ruff).

## 5. Run the web app

```powershell
vacation-web
```
Or:
```powershell
streamlit run src/vacation_planner/app.py
```

Then open **http://localhost:8501** in your browser.

- Fill in the **"Plan with vacation-planner agent"** form and click **Generate plan**.
  The app shells out to `opencode run --agent vacation-planner ...` and displays
  the result (this can take a few minutes on a local model).
- Use **Saved trips** to manually add/list/remove trips.
- Plans are saved to `~/.vacation_planner/plans/`. Trips are saved to
  `~/.vacation_planner/trips.json`.

## 6. Run the CLI (optional)

```powershell
vacation add Paris --start 2026-07-01 --end 2026-07-10 --budget 1500
vacation list
vacation clear
```

## 7. Run tests

```powershell
pytest -q
```

## Configuration knobs

| Variable / setting | Default | Purpose |
|---|---|---|
| `VACATION_AGENT_DIR` | current working directory | Directory where `opencode run` is invoked (should contain `.opencode/agents/`) |
| `VACATION_AGENT_NAME` | `vacation-planner` | Which OpenCode agent to invoke |
| OpenCode `model` (`opencode.jsonc`) | (your config) | LLM used by the coordinator + subagents |

Set env vars before launching the web app, e.g. (PowerShell):
```powershell
$env:VACATION_AGENT_DIR = "C:\path\to\vacation-planner"
$env:VACATION_AGENT_NAME = "vacation-planner"
vacation-web
```

## Troubleshooting

- **`opencode` not found** — reopen your terminal after install so PATH refreshes.
- **Agent not found / no plan generated** — make sure `.opencode/agents/*.md`
  are present in the working dir (or copied globally) and that `opencode run --agent vacation-planner "hi"` works on its own.
- **Plan takes very long / times out** — local models are slow for multi-agent
  coordination; try a larger/faster model. The web UI timeout is 15 minutes.
- **Relative import error when running `app.py` directly** — fixed in this repo
  (imports fall back to script mode). Make sure you have the latest code.
- **Ollama model missing** — run `ollama list` and `ollama pull <model>`.

## Recreating the solution from scratch (summary)

1. Install Git, Python, OpenCode, and a model (Ollama or cloud).
2. `git clone` this repo (or copy the files).
3. Put the four `.md` files from `.opencode/agents/` into your OpenCode agents
   folder (they're already in the repo).
4. Set your model in `~/.config/opencode/opencode.jsonc`.
5. `python -m venv .venv && .venv\Scripts\activate && pip install -e ".[dev,web]"`
6. `vacation-web` → open http://localhost:8501.
