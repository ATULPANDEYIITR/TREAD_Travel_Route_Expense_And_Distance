"""Recurring route detection tests."""

import pytest


def test_detects_repeated_route_with_mode(service, journey_payload):
    for day in (20, 21, 22):
        service.create(dict(journey_payload, trip_date=f"2026-12-{day}"))
    service.create(dict(journey_payload, mode="car", trip_date="2026-12-23"))
    groups = service.recurring_routes(minimum_trips=3)
    assert len(groups) == 1
    assert groups[0]["trip_count"] == 3
    assert groups[0]["mode"] == "train"


def test_minimum_trips_must_be_at_least_two(service):
    with pytest.raises(ValueError):
        service.recurring_routes(minimum_trips=1)
