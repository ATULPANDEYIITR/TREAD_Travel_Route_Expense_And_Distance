"""Backward-compatible in-memory service for generic project records."""

from __future__ import annotations

from collections.abc import Mapping
from .models import ProjectRecord


class ProjectService:
    """Small legacy service retained for existing callers and tests."""

    def __init__(self) -> None:
        self._records: dict[str, ProjectRecord] = {}

    def create(self, payload: Mapping) -> dict:
        if not isinstance(payload, Mapping) or not payload:
            raise ValueError("payload must be a non-empty mapping")
        record = ProjectRecord(data=dict(payload))
        self._records[record.id] = record
        return {**record.data, "id": record.id}

    def get(self, record_id: str) -> dict:
        record = self._records.get(record_id)
        if record is None:
            raise KeyError(f"Record not found: {record_id}")
        return {**record.data, "id": record.id}

    def list(self) -> list[dict]:
        return [{**record.data, "id": record.id} for record in self._records.values()]
