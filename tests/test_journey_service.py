"""Journey service and persistence integration tests."""

import pytest

from tread_travel_route_expense_and_distance.persistence.journey_repository import JourneyNotFoundError


def test_create_survives_service_restart(service, journey_payload, tmp_path):
    created = service.create(journey_payload)
    second_service = type(service)(db_path=tmp_path / "test-tread.sqlite3")
    assert second_service.get(created["id"])["total_cost"] == "210.00"


def test_filtering_and_pagination(service, journey_payload):
    service.create(journey_payload)
    other = dict(journey_payload, origin="Delhi", destination="Agra", mode="Car", trip_date="2026-12-21")
    service.create(other)
    assert len(service.list(mode="train")) == 1
    assert len(service.list(origin="Delhi")) == 1
    assert len(service.list(limit=1)) == 1


def test_update_and_delete_are_audited(service, journey_payload):
    created = service.create(journey_payload, actor="tester")
    updated = service.update(created["id"], dict(journey_payload, fare_amount="155.00"), actor="tester")
    assert updated["total_cost"] == "220.00"
    events = service.audit_events(created["id"])
    assert [event["action"] for event in events] == ["journey.updated", "journey.created"]
    assert service.delete(created["id"], actor="tester") is True
    assert service.delete(created["id"], actor="tester") is False
    with pytest.raises(JourneyNotFoundError):
        service.get(created["id"])


def test_create_many_is_atomic(service, journey_payload):
    invalid = dict(journey_payload, distance_km="0")
    with pytest.raises(ValueError):
        service.create_many([journey_payload, invalid])
    assert service.list() == []


def test_parameterized_filter_treats_sql_as_data(service, journey_payload):
    service.create(journey_payload)
    assert service.list(mode="' OR 1=1 --") == []


def test_database_backup_is_readable(service, journey_payload, tmp_path):
    service.create(journey_payload)
    backup = tmp_path / "backup.sqlite3"
    service.backup(backup)
    restored = type(service)(db_path=backup)
    assert len(restored.list()) == 1


def test_system_fields_cannot_be_forged_on_create(service, journey_payload):
    with pytest.raises(ValueError, match="system-managed"):
        service.create(dict(journey_payload, id="caller-controlled"))
    with pytest.raises(ValueError, match="system-managed"):
        service.create(dict(journey_payload, created_at="2000-01-01T00:00:00+00:00"))


def test_legacy_generic_record_cannot_override_its_identifier():
    from tread_travel_route_expense_and_distance.service import ProjectService

    generic = ProjectService()
    record = generic.create({"id": "spoofed", "name": "record"})
    assert record["id"] != "spoofed"
    assert generic.get(record["id"])["id"] == record["id"]


@pytest.mark.parametrize("payload", [None, [], "not-a-mapping"])
def test_create_rejects_non_mapping_payloads(service, payload):
    with pytest.raises(ValueError, match="mapping"):
        service.create(payload)


def test_create_many_rejects_non_mapping_items(service):
    with pytest.raises(ValueError, match="mapping"):
        service.create_many([None])
    assert service.list() == []


def test_update_rejects_non_mapping_payload(service):
    with pytest.raises(ValueError, match="mapping"):
        service.update("missing", None)
