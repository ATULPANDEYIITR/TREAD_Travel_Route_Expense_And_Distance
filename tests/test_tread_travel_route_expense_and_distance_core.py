"""Automated tests for TREAD_Travel_Route_Expense_And_Distance."""
from tread_travel_route_expense_and_distance.service import ProjectService

def test_service_creates_and_retrieves_records():
    service = ProjectService()
    record = service.create({"name": "sample"})
    assert service.get(record["id"])["name"] == "sample"

def test_service_rejects_empty_payload():
    service = ProjectService()
    try:
        service.create({})
    except ValueError:
        pass
    else:
        raise AssertionError("Empty payload must be rejected")
