"""Framework-neutral application facade for embedding TREAD in other systems."""

from __future__ import annotations

from pathlib import Path
from collections.abc import Mapping
from typing import Any

from .journeys import JourneyService
from .service import ProjectService

# Backward compatibility for the original scaffold API.
service = ProjectService()


def create_record(payload: dict) -> dict:
    """Create a legacy generic in-memory record."""
    return service.create(payload)


def get_record(record_id: str) -> dict:
    """Retrieve a legacy generic in-memory record."""
    return service.get(record_id)


def create_journey(payload: Mapping[str, Any], db_path: str | Path | None = None) -> dict:
    return JourneyService(db_path=db_path).create(payload)


def get_journey(journey_id: str, db_path: str | Path | None = None) -> dict:
    return JourneyService(db_path=db_path).get(journey_id)


def list_journeys(db_path: str | Path | None = None, **filters: Any) -> list[dict]:
    return JourneyService(db_path=db_path).list(**filters)


def update_journey(journey_id: str, payload: Mapping[str, Any], db_path: str | Path | None = None) -> dict:
    return JourneyService(db_path=db_path).update(journey_id, payload)


def delete_journey(journey_id: str, db_path: str | Path | None = None) -> bool:
    return JourneyService(db_path=db_path).delete(journey_id)


def journey_analytics(db_path: str | Path | None = None) -> dict:
    return JourneyService(db_path=db_path).analytics()
