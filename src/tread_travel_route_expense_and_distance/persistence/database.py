"""SQLite connection management, schema versioning, and safe backups."""

from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path
import sqlite3
from collections.abc import Iterator

SCHEMA_VERSION = 1


class SQLiteDatabase:
    """Owns SQLite connections and applies idempotent schema migrations."""

    def __init__(self, path: str | Path = "data/tread.sqlite3") -> None:
        self.path = str(path)
        if self.path == ":memory:":
            raise ValueError("in-memory SQLite is not supported by the multi-connection repository")
        Path(self.path).expanduser().resolve().parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path, timeout=10.0)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA busy_timeout = 10000")
        return connection

    @contextmanager
    def read(self) -> Iterator[sqlite3.Connection]:
        connection = self.connect()
        try:
            yield connection
        finally:
            connection.close()

    @contextmanager
    def transaction(self) -> Iterator[sqlite3.Connection]:
        connection = self.connect()
        try:
            connection.execute("BEGIN IMMEDIATE")
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def initialize(self) -> None:
        with self.read() as connection:
            connection.execute("PRAGMA journal_mode = WAL")
            connection.execute(
                "CREATE TABLE IF NOT EXISTS schema_migrations "
                "(version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)"
            )
            current = connection.execute("SELECT COALESCE(MAX(version), 0) FROM schema_migrations").fetchone()[0]
            if current > SCHEMA_VERSION:
                raise RuntimeError(
                    f"Database schema version {current} is newer than supported version {SCHEMA_VERSION}"
                )
            if current < 1:
                connection.executescript(
                    """
                    CREATE TABLE journeys (
                        id TEXT PRIMARY KEY,
                        origin TEXT NOT NULL,
                        destination TEXT NOT NULL,
                        distance_km TEXT NOT NULL,
                        trip_date TEXT NOT NULL,
                        mode TEXT NOT NULL,
                        currency TEXT NOT NULL,
                        fare_amount TEXT NOT NULL,
                        toll_amount TEXT NOT NULL,
                        parking_amount TEXT NOT NULL,
                        transfer_amount TEXT NOT NULL,
                        fuel_amount TEXT NOT NULL,
                        other_amount TEXT NOT NULL,
                        passengers INTEGER NOT NULL CHECK (passengers >= 1),
                        duration_minutes INTEGER CHECK (duration_minutes IS NULL OR duration_minutes >= 0),
                        notes TEXT NOT NULL DEFAULT '',
                        created_at TEXT NOT NULL
                    );
                    CREATE INDEX journeys_trip_date_idx ON journeys(trip_date DESC);
                    CREATE INDEX journeys_route_mode_idx ON journeys(origin COLLATE NOCASE, destination COLLATE NOCASE, mode);
                    CREATE INDEX journeys_mode_date_idx ON journeys(mode, trip_date DESC);
                    CREATE TABLE audit_events (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        entity_type TEXT NOT NULL,
                        entity_id TEXT NOT NULL,
                        action TEXT NOT NULL,
                        actor TEXT NOT NULL,
                        occurred_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                        payload_json TEXT NOT NULL DEFAULT '{}'
                    );
                    CREATE INDEX audit_entity_idx ON audit_events(entity_type, entity_id, occurred_at DESC);
                    """
                )
                connection.execute("INSERT INTO schema_migrations(version) VALUES (1)")
                connection.commit()

    def backup(self, destination: str | Path) -> Path:
        """Create a consistent SQLite backup using SQLite's online backup API."""
        target_path = Path(destination).expanduser().resolve()
        source_path = Path(self.path).expanduser().resolve()
        if target_path == source_path:
            raise ValueError("backup destination must differ from the active database path")
        target_path.parent.mkdir(parents=True, exist_ok=True)
        source = self.connect()
        target = sqlite3.connect(str(target_path))
        try:
            source.backup(target)
        finally:
            target.close()
            source.close()
        return target_path
