"""Journey application service and use cases."""

from __future__ import annotations

from pathlib import Path
from collections.abc import Iterable, Mapping
from typing import Any
import os

from .models import Journey
from .persistence import SQLiteJourneyRepository


class JourneyService:
    """Orchestrates validated journey use cases over a durable repository."""

    def __init__(
        self, repository: SQLiteJourneyRepository | None = None, db_path: str | Path | None = None,
    ) -> None:
        if repository is not None and db_path is not None:
            raise ValueError("provide repository or db_path, not both")
        if repository is not None:
            self.repository = repository
        else:
            path = db_path or os.environ.get("TREAD_DATABASE_PATH", "data/tread.sqlite3")
            self.repository = SQLiteJourneyRepository(path)

    def create(self, payload: Mapping[str, Any], actor: str = "system") -> dict[str, Any]:
        if not isinstance(payload, Mapping):
            raise ValueError("journey payload must be a mapping")
        if "id" in payload or "created_at" in payload:
            raise ValueError("id and created_at are system-managed fields")
        journey = Journey.from_mapping(payload)
        return self.repository.add(journey, actor).to_dict()

    def create_many(self, payloads: Iterable[Mapping[str, Any]], actor: str = "system") -> list[dict[str, Any]]:
        items = list(payloads)
        if any(not isinstance(payload, Mapping) for payload in items):
            raise ValueError("each journey payload must be a mapping")
        if any("id" in payload or "created_at" in payload for payload in items):
            raise ValueError("id and created_at are system-managed fields")
        journeys = [Journey.from_mapping(payload) for payload in items]
        return [journey.to_dict() for journey in self.repository.add_many(journeys, actor)]

    def get(self, journey_id: str) -> dict[str, Any]:
        return self.repository.get(journey_id).to_dict()

    def list(self, **filters: Any) -> list[dict[str, Any]]:
        return [journey.to_dict() for journey in self.repository.list(**filters)]

    def update(
        self, journey_id: str, payload: Mapping[str, Any], actor: str = "system"
    ) -> dict[str, Any]:
        if not isinstance(payload, Mapping):
            raise ValueError("journey payload must be a mapping")
        current = self.repository.get(journey_id)
        data = dict(payload)
        data["id"] = journey_id
        data["created_at"] = current.created_at
        journey = Journey.from_mapping(data)
        return self.repository.update(journey, actor).to_dict()

    def delete(self, journey_id: str, actor: str = "system") -> bool:
        return self.repository.delete(journey_id, actor)

    def audit_events(self, journey_id: str | None = None, limit: int = 100) -> list[dict[str, Any]]:
        return self.repository.audit_events(journey_id, limit)

    def backup(self, destination: str | Path) -> str:
        return str(self.repository.database.backup(destination))

    def analytics(self) -> dict[str, Any]:
        from .analytics.commute_patterns import summarize_journeys
        journeys = [
            Journey.from_mapping({key: value for key, value in item.items() if key not in {"total_cost", "cost_per_km"}})
            for item in self.list(limit=100000)
        ]
        return summarize_journeys(journeys)

    def recurring_routes(self, minimum_trips: int = 3) -> list[dict[str, Any]]:
        from .services.recurring_trip_detection import detect_recurring_trips
        journeys = [
            Journey.from_mapping({key: value for key, value in item.items() if key not in {"total_cost", "cost_per_km"}})
            for item in self.list(limit=100000)
        ]
        return detect_recurring_trips(journeys, minimum_trips=minimum_trips)
