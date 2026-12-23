"""Streamlit web UI for the vacation planner."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import streamlit as st

try:  # imported as part of the package (e.g. `vacation-web`)
    from .agent import PlanRequest, run_planner
    from .models import Trip
    from .storage import load_trips, save_trips
except ImportError:  # run directly: `streamlit run src/vacation_planner/app.py`
    from agent import PlanRequest, run_planner
    from models import Trip
    from storage import load_trips, save_trips


def main() -> None:
    """Entry point for the 'vacation-web' command."""
    subprocess.run(
        [sys.executable, "-m", "streamlit", "run", str(Path(__file__))],
        check=True,
    )


st.set_page_config(page_title="Vacation Planner", page_icon="🏖️")
st.title("🏖️ Vacation Planner")


def refresh() -> None:
    st.session_state["trips"] = load_trips()


if "trips" not in st.session_state:
    refresh()

# --- Plan with the OpenCode vacation-planner agent -------------------------
st.header("🤖 Plan with vacation-planner agent")
with st.form("agent_plan"):
    dest = st.text_input("Destination")
    c1, c2 = st.columns(2)
    with c1:
        a_start = st.date_input("Start date", key="a_start")
    with c2:
        a_end = st.date_input("End date", key="a_end")
    departure = st.text_input("Departure city / airport", placeholder="e.g. NYC (JFK/EWR)")
    travelers = st.text_input("Travelers", value="2 adults")
    budget = st.number_input("Total budget ($)", min_value=0, step=100)
    style = st.text_input("Travel style / preferences", placeholder="e.g. relaxed, beach, vegetarian")
    notes = st.text_area("Must-see sites or constraints", placeholder="e.g. snorkeling, no early flights")
    submitted = st.form_submit_button("Generate plan", type="primary")

if submitted:
    if not dest.strip():
        st.warning("Enter a destination first.")
    else:
        req = PlanRequest(
            destination=dest.strip(),
            start=a_start.isoformat(),
            end=a_end.isoformat(),
            departure=departure.strip(),
            travelers=travelers.strip(),
            budget=str(budget) if budget else "",
            style=style.strip(),
            notes=notes.strip(),
        )
        with st.spinner("vacation-planner agent is researching flights, lodging, and activities..."):
            try:
                st.session_state["plan"] = run_planner(req)
                st.session_state["plan_dest"] = dest.strip()
            except Exception as exc:  # noqa: BLE001 - surface agent errors in the UI
                st.error(f"Agent failed: {exc}")

if st.session_state.get("plan"):
    plan = st.session_state["plan"]
    safe_name = "".join(c if c.isalnum() else "_" for c in st.session_state.get("plan_dest", "trip"))
    plan_dir = Path.home() / ".vacation_planner" / "plans"
    plan_dir.mkdir(parents=True, exist_ok=True)
    plan_file = plan_dir / f"{safe_name}.md"
    plan_file.write_text(plan, encoding="utf-8")
    st.subheader(f"Plan for {st.session_state.get('plan_dest', 'your trip')}")
    st.download_button("⬇️ Download plan (.md)", data=plan, file_name=plan_file.name)
    st.markdown(plan)

st.divider()

# --- Saved trips ----------------------------------------------------------
st.header("📍 Saved trips")
with st.expander("➕ Add a trip manually"):
    with st.form("add_trip"):
        destination = st.text_input("Destination")
        col1, col2 = st.columns(2)
        with col1:
            start = st.date_input("Start date")
        with col2:
            end = st.date_input("End date")
        budget_value = st.number_input("Budget ($)", min_value=0.0, step=50.0)
        if st.form_submit_button("Add trip", type="primary") and destination:
            trips = load_trips()
            trips.append(
                Trip(
                    destination=destination,
                    start=start.isoformat(),
                    end=end.isoformat(),
                    budget=budget_value,
                )
            )
            save_trips(trips)
            refresh()
            st.rerun()

trips = st.session_state["trips"]
if not trips:
    st.info("No trips planned yet. Add your first vacation above!")
else:
    st.subheader(f"Your trips ({len(trips)})")
    to_remove: list[int] = []
    for i, trip in enumerate(trips):
        with st.container(border=True):
            st.markdown(f"### 📍 {trip.destination}")
            st.write(f"**{trip.start} → {trip.end}** — budget ${trip.budget:,.2f}")
            if st.button("🗑️ Remove", key=f"remove-{i}"):
                to_remove.append(i)
    if to_remove:
        remaining = [t for j, t in enumerate(trips) if j not in to_remove]
        save_trips(remaining)
        refresh()
        st.rerun()
