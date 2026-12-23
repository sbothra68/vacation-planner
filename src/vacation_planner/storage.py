"""Simple JSON-file persistence for trips."""

from __future__ import annotations

import json
from pathlib import Path

try:  # imported as part of the package
    from .models import Trip
except ImportError:  # run directly as scripts
    from models import Trip

DEFAULT_PATH = Path.home() / ".vacation_planner" / "trips.json"


def load_trips(path: Path = DEFAULT_PATH) -> list[Trip]:
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    return [Trip(**item) for item in data]


def save_trips(trips: list[Trip], path: Path = DEFAULT_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps([trip.__dict__ for trip in trips], indent=2),
        encoding="utf-8",
    )