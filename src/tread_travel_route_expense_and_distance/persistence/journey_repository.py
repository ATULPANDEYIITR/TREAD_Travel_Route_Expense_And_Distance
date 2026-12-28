"""Parameterized SQLite repository for journeys and audit events."""

from __future__ import annotations

from datetime import date, datetime, timezone
from decimal import Decimal
import json
import sqlite3
from collections.abc import Iterable
from typing import Any

from ..models import COST_FIELDS, Journey
from .database import SQLiteDatabase


class JourneyNotFoundError(LookupError):
    """Raised when a journey identifier does not exist."""


class SQLiteJourneyRepository:
    def __init__(self, database: SQLiteDatabase | str = "data/tread.sqlite3") -> None:
        self.database = database if isinstance(database, SQLiteDatabase) else SQLiteDatabase(database)

    @staticmethod
    def _values(journey: Journey) -> tuple[Any, ...]:
        return (
            journey.id, journey.origin, journey.destination, format(journey.distance_km, "f"),
            journey.trip_date.isoformat(), journey.mode, journey.currency,
            *(format(getattr(journey, name), "f") for name in COST_FIELDS),
            journey.passengers, journey.duration_minutes, journey.notes, journey.created_at,
        )

    @staticmethod
    def _from_row(row: sqlite3.Row) -> Journey:
        values = dict(row)
        values["distance_km"] = Decimal(values["distance_km"])
        for name in COST_FIELDS:
            values[name] = Decimal(values[name])
        values["trip_date"] = date.fromisoformat(values["trip_date"])
        return Journey(**values)

    @staticmethod
    def _audit(connection: sqlite3.Connection, journey: Journey, action: str, actor: str = "system") -> None:
        payload = {
            "origin": journey.origin, "destination": journey.destination,
            "trip_date": journey.trip_date.isoformat(), "currency": journey.currency,
            "total_cost": format(journey.total_cost, "f"),
        }
        connection.execute(
            "INSERT INTO audit_events(entity_type, entity_id, action, actor, occurred_at, payload_json) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            ("journey", journey.id, action, actor, datetime.now(timezone.utc).isoformat(), json.dumps(payload)),
        )

    def add_many(self, journeys: Iterable[Journey], actor: str = "system") -> list[Journey]:
        items = list(journeys)
        if not items:
            return []
        sql = """INSERT INTO journeys (
            id, origin, destination, distance_km, trip_date, mode, currency,
            fare_amount, toll_amount, parking_amount, transfer_amount, fuel_amount, other_amount,
            passengers, duration_minutes, notes, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)"""
        with self.database.transaction() as connection:
            for journey in items:
                connection.execute(sql, self._values(journey))
                self._audit(connection, journey, "journey.created", actor)
        return items

    def add(self, journey: Journey, actor: str = "system") -> Journey:
        return self.add_many([journey], actor)[0]

    def get(self, journey_id: str) -> Journey:
        with self.database.read() as connection:
            row = connection.execute("SELECT * FROM journeys WHERE id = ?", (journey_id,)).fetchone()
        if row is None:
            raise JourneyNotFoundError(f"Journey not found: {journey_id}")
        return self._from_row(row)

    def list(
        self, *, origin: str | None = None, destination: str | None = None,
        mode: str | None = None, currency: str | None = None,
        start_date: str | date | None = None, end_date: str | date | None = None,
        limit: int = 100, offset: int = 0,
    ) -> list[Journey]:
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 100000:
            raise ValueError("limit must be an integer between 1 and 100000")
        if isinstance(offset, bool) or not isinstance(offset, int) or offset < 0:
            raise ValueError("offset must be a non-negative integer")
        clauses: list[str] = []
        parameters: list[Any] = []
        for column, value in (("origin", origin), ("destination", destination), ("mode", mode), ("currency", currency)):
            if value is not None:
                if not isinstance(value, str) or not value.strip():
                    raise ValueError(f"{column} filter must be non-empty text")
                clauses.append(f"{column} = ? COLLATE NOCASE")
                parameters.append(value.strip())
        for column, value in (("trip_date >= ?", start_date), ("trip_date <= ?", end_date)):
            if value is not None:
                parsed = value.isoformat() if isinstance(value, date) else str(value)
                try:
                    date.fromisoformat(parsed)
                except ValueError:
                    raise ValueError("date filters must use ISO format YYYY-MM-DD") from None
                clauses.append(column)
                parameters.append(parsed)
        where = f" WHERE {' AND '.join(clauses)}" if clauses else ""
        query = f"SELECT * FROM journeys{where} ORDER BY trip_date DESC, created_at DESC LIMIT ? OFFSET ?"
        parameters.extend((limit, offset))
        with self.database.read() as connection:
            rows = connection.execute(query, parameters).fetchall()
        return [self._from_row(row) for row in rows]

    def update(self, journey: Journey, actor: str = "system") -> Journey:
        assignments = (
            "origin = ?, destination = ?, distance_km = ?, trip_date = ?, mode = ?, currency = ?, "
            "fare_amount = ?, toll_amount = ?, parking_amount = ?, transfer_amount = ?, fuel_amount = ?, "
            "other_amount = ?, passengers = ?, duration_minutes = ?, notes = ?"
        )
        values = self._values(journey)
        with self.database.transaction() as connection:
            cursor = connection.execute(
                f"UPDATE journeys SET {assignments} WHERE id = ?", (*values[1:16], journey.id)
            )
            if cursor.rowcount == 0:
                raise JourneyNotFoundError(f"Journey not found: {journey.id}")
            self._audit(connection, journey, "journey.updated", actor)
        return journey

    def delete(self, journey_id: str, actor: str = "system") -> bool:
        with self.database.transaction() as connection:
            row = connection.execute("SELECT * FROM journeys WHERE id = ?", (journey_id,)).fetchone()
            if row is None:
                return False
            journey = self._from_row(row)
            connection.execute("DELETE FROM journeys WHERE id = ?", (journey_id,))
            self._audit(connection, journey, "journey.deleted", actor)
        return True

    def audit_events(self, journey_id: str | None = None, limit: int = 100) -> list[dict[str, Any]]:
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 10000:
            raise ValueError("limit must be between 1 and 10000")
        with self.database.read() as connection:
            if journey_id is None:
                rows = connection.execute(
                    "SELECT * FROM audit_events ORDER BY occurred_at DESC, id DESC LIMIT ?", (limit,)
                ).fetchall()
            else:
                rows = connection.execute(
                    "SELECT * FROM audit_events WHERE entity_type = 'journey' AND entity_id = ? "
                    "ORDER BY occurred_at DESC, id DESC LIMIT ?", (journey_id, limit)
                ).fetchall()
        result = []
        for row in rows:
            item = dict(row)
            item["payload"] = json.loads(item.pop("payload_json"))
            result.append(item)
        return result
