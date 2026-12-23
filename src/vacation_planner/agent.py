"""Invoke the local OpenCode 'vacation-planner' agent."""

from __future__ import annotations

import json
import os
import subprocess
from dataclasses import dataclass
from pathlib import Path

# Default to the current working directory so repo-local `.opencode/agents/` are found.
# Override with VACATION_AGENT_DIR if your agents live elsewhere.
DEFAULT_AGENT_DIR = Path.cwd()
DEFAULT_AGENT = "vacation-planner"


@dataclass
class PlanRequest:
    destination: str
    start: str
    end: str
    departure: str = ""
    travelers: str = "2 adults"
    budget: str = ""
    style: str = ""
    notes: str = ""


def build_prompt(req: PlanRequest) -> str:
    lines = [
        "Plan my vacation with real options and estimated costs.",
        f"- Destination: {req.destination}",
        f"- Dates: {req.start} to {req.end}",
    ]
    if req.departure:
        lines.append(f"- Departure city/airport: {req.departure}")
    lines.append(f"- Travelers: {req.travelers}")
    if req.budget:
        lines.append(f"- Total budget: ${req.budget}")
    if req.style:
        lines.append(f"- Travel style/preferences: {req.style}")
    if req.notes:
        lines.append(f"- Must-see / constraints: {req.notes}")
    lines.append(
        "Please follow your coordinator workflow, delegate to the flight, "
        "lodging, and activities subagents, and return a complete plan."
    )
    return "\n".join(lines)


def run_planner(req: PlanRequest, timeout: int = 900) -> str:
    """Run `opencode run --agent vacation-planner` and return the combined text."""
    cwd = Path(os.environ.get("VACATION_AGENT_DIR", DEFAULT_AGENT_DIR))
    agent = os.environ.get("VACATION_AGENT_NAME", DEFAULT_AGENT)
    cmd = ["opencode", "run", "--agent", agent, "--format", "json", "--auto", build_prompt(req)]
    result = subprocess.run(
        cmd,
        cwd=str(cwd),
        capture_output=True,
        text=True,
        timeout=timeout,
        encoding="utf-8",
        errors="replace",
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or f"opencode exited with {result.returncode}")

    chunks: list[str] = []
    for line in result.stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "text":
            text = event.get("part", {}).get("text", "")
            if text:
                chunks.append(text)
    if not chunks:
        raise RuntimeError("The agent returned no text. Check OpenCode logs for details.")
    return "\n".join(chunks)
