"""Command-line interface for recording and reviewing journeys."""

from __future__ import annotations

import argparse
import json
import os
import sys

from .journeys import JourneyService
from .io.csv_io import export_journeys_csv


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="tread", description="Track journey distance and real travel costs.")
    parser.add_argument("--database", default=os.environ.get("TREAD_DATABASE_PATH", "data/tread.sqlite3"))
    commands = parser.add_subparsers(dest="command", required=True)

    add = commands.add_parser("add", help="record a journey")
    for flag in ("origin", "destination", "distance-km", "date", "mode"):
        add.add_argument(f"--{flag}", required=True)
    add.add_argument("--currency", default="INR")
    for flag in ("fare", "toll", "parking", "transfer", "fuel", "other"):
        add.add_argument(f"--{flag}", default="0.00")
    add.add_argument("--passengers", type=int, default=1)
    add.add_argument("--duration-minutes", type=int)
    add.add_argument("--notes", default="")

    listing = commands.add_parser("list", help="list recorded journeys")
    listing.add_argument("--mode")
    listing.add_argument("--limit", type=int, default=100)

    show = commands.add_parser("show", help="show one journey")
    show.add_argument("journey_id")

    delete = commands.add_parser("delete", help="delete one journey")
    delete.add_argument("journey_id")

    commands.add_parser("summary", help="show spending and distance analytics")
    recurring = commands.add_parser("recurring", help="find repeated commute patterns")
    recurring.add_argument("--minimum-trips", type=int, default=3)

    export = commands.add_parser("export-csv", help="export journeys to spreadsheet-safe CSV")
    export.add_argument("destination")

    backup = commands.add_parser("backup", help="create a consistent SQLite backup")
    backup.add_argument("destination")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    service = JourneyService(db_path=args.database)
    try:
        if args.command == "add":
            payload = {
                "origin": args.origin, "destination": args.destination, "distance_km": args.distance_km,
                "trip_date": args.date, "mode": args.mode, "currency": args.currency,
                "fare_amount": args.fare, "toll_amount": args.toll, "parking_amount": args.parking,
                "transfer_amount": args.transfer, "fuel_amount": args.fuel, "other_amount": args.other,
                "passengers": args.passengers, "duration_minutes": args.duration_minutes, "notes": args.notes,
            }
            result = service.create(payload, actor="cli")
        elif args.command == "list":
            result = service.list(mode=args.mode, limit=args.limit)
        elif args.command == "show":
            result = service.get(args.journey_id)
        elif args.command == "delete":
            result = {"deleted": service.delete(args.journey_id, actor="cli")}
        elif args.command == "summary":
            result = service.analytics()
        elif args.command == "recurring":
            result = service.recurring_routes(args.minimum_trips)
        elif args.command == "export-csv":
            result = {"exported_to": str(export_journeys_csv(service, args.destination))}
        elif args.command == "backup":
            result = {"backup": service.backup(args.destination)}
        else:
            return 2
    except (ValueError, LookupError, OSError) as error:
        print(f"tread: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, ensure_ascii=False, default=str))
    return 0
