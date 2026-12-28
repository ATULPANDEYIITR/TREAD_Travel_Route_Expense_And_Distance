"""Framework-neutral API facade tests."""

from tread_travel_route_expense_and_distance.api import create_journey, get_journey, list_journeys


def test_api_facade_operates_on_durable_journeys(journey_payload, tmp_path):
    database = tmp_path / "api.sqlite3"
    created = create_journey(journey_payload, database)
    assert get_journey(created["id"], database)["total_cost"] == "210.00"
    assert len(list_journeys(database, mode="train")) == 1
