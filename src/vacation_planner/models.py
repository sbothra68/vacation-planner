"""Core data models for vacations."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Trip:
    """A single vacation trip."""

    destination: str
    start: str  # ISO date string, e.g. "2026-07-01"
    end: str
    budget: float = 0.0
    notes: list[str] = field(default_factory=list)

    def summary(self) -> str:
        return f"{self.destination} ({self.start} -> {self.end}) - budget ${self.budget:,.2f}"