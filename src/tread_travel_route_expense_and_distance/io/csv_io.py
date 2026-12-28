"""Validated CSV interchange for journey records."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

from ..journeys import JourneyService

CSV_FIELDS = [
    "origin", "destination", "distance_km", "trip_date", "mode", "currency",
    "fare_amount", "toll_amount", "parking_amount", "transfer_amount", "fuel_amount",
    "other_amount", "passengers", "duration_minutes", "notes",
]


def _spreadsheet_safe(value: Any) -> Any:
    if isinstance(value, str) and value.startswith(("=", "+", "-", "@", "\t", "\r")):
        return "'" + value
    return value


def export_journeys_csv(service: JourneyService, destination: str | Path) -> Path:
    path = Path(destination).expanduser().resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    records = service.list(limit=100000)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS, extrasaction="ignore")
        writer.writeheader()
        for record in records:
            writer.writerow({field: _spreadsheet_safe(record.get(field, "")) for field in CSV_FIELDS})
    return path


def import_journeys_csv(service: JourneyService, source: str | Path, actor: str = "csv-import") -> int:
    path = Path(source).expanduser().resolve()
    with path.open("r", newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None or not set(CSV_FIELDS).issubset(set(reader.fieldnames)):
            missing = sorted(set(CSV_FIELDS) - set(reader.fieldnames or []))
            raise ValueError(f"CSV is missing required columns: {', '.join(missing)}")
        rows = [dict(row) for row in reader]
    if not rows:
        return 0
    for index, row in enumerate(rows, start=2):
        if None in row:
            raise ValueError(f"CSV row {index} contains extra columns")
        for key in ("passengers", "duration_minutes"):
            raw_value = row.get(key) or ""
            if raw_value.strip() == "":
                row[key] = None if key == "duration_minutes" else 1
            else:
                row[key] = int(raw_value)
        for key in (
            "fare_amount", "toll_amount", "parking_amount", "transfer_amount", "fuel_amount", "other_amount"
        ):
            if not (row.get(key) or "").strip():
                row[key] = "0.00"
    service.create_many(rows, actor=actor)
    return len(rows)
