"""SQLite database boundary tests."""

import pytest

from tread_travel_route_expense_and_distance.persistence.database import SQLiteDatabase


def test_in_memory_database_is_rejected_for_multi_connection_storage():
    with pytest.raises(ValueError, match="in-memory"):
        SQLiteDatabase(":memory:")


def test_backup_cannot_overwrite_active_database(service, tmp_path):
    with pytest.raises(ValueError, match="differ"):
        service.backup(tmp_path / "test-tread.sqlite3")
