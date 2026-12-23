"""Command-line interface for the vacation planner."""

from __future__ import annotations

import argparse
import sys

from .models import Trip
from .storage import load_trips, save_trips


def cmd_list(_args: argparse.Namespace) -> int:
    trips = load_trips()
    if not trips:
        print("No trips planned yet. Use 'vacation add' to plan one!")
        return 0
    for i, trip in enumerate(trips, start=1):
        print(f"{i}. {trip.summary()}")
    return 0


def cmd_add(args: argparse.Namespace) -> int:
    trips = load_trips()
    trips.append(
        Trip(
            destination=args.destination,
            start=args.start,
            end=args.end,
            budget=args.budget,
        )
    )
    save_trips(trips)
    print(f"Planned: {trips[-1].summary()}")
    return 0


def cmd_clear(_args: argparse.Namespace) -> int:
    save_trips([])
    print("All trips cleared.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="vacation", description="Plan your vacations.")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="List planned trips").set_defaults(func=cmd_list)

    add = sub.add_parser("add", help="Add a new trip")
    add.add_argument("destination")
    add.add_argument("--start", required=True, help="Start date (YYYY-MM-DD)")
    add.add_argument("--end", required=True, help="End date (YYYY-MM-DD)")
    add.add_argument("--budget", type=float, default=0.0)
    add.set_defaults(func=cmd_add)

    sub.add_parser("clear", help="Remove all trips").set_defaults(func=cmd_clear)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())