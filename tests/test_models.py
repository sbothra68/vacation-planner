from vacation_planner.models import Trip


def test_trip_summary():
    trip = Trip(destination="Paris", start="2026-07-01", end="2026-07-10", budget=1500)
    assert trip.summary() == "Paris (2026-07-01 -> 2026-07-10) - budget $1,500.00"


def test_trip_defaults():
    trip = Trip(destination="Rome", start="2026-05-01", end="2026-05-07")
    assert trip.budget == 0.0
    assert trip.notes == []