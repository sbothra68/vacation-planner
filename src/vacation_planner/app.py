"""Streamlit web UI for the vacation planner."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import streamlit as st

try:  # imported as part of the package (e.g. `vacation-web`)
    from .models import Trip
    from .storage import load_trips, save_trips
except ImportError:  # run directly: `streamlit run src/vacation_planner/app.py`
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

# --- Add a trip -----------------------------------------------------------
with st.expander("➕ Plan a new trip", expanded=not st.session_state["trips"]):
    with st.form("add_trip"):
        destination = st.text_input("Destination")
        col1, col2 = st.columns(2)
        with col1:
            start = st.date_input("Start date")
        with col2:
            end = st.date_input("End date")
        budget = st.number_input("Budget ($)", min_value=0.0, step=50.0)
        if st.form_submit_button("Add trip", type="primary") and destination:
            trips = load_trips()
            trips.append(
                Trip(
                    destination=destination,
                    start=start.isoformat(),
                    end=end.isoformat(),
                    budget=budget,
                )
            )
            save_trips(trips)
            refresh()
            st.rerun()

# --- Existing trips -------------------------------------------------------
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