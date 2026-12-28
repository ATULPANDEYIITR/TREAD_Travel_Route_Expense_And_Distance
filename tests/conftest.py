"""Shared pytest fixtures."""

import pytest

from tread_travel_route_expense_and_distance.journeys import JourneyService


@pytest.fixture
def service(tmp_path):
    return JourneyService(db_path=tmp_path / "test-tread.sqlite3")


@pytest.fixture
def journey_payload():
    return {
        "origin": "Lucknow", "destination": "Kanpur", "distance_km": "82.5",
        "trip_date": "2026-12-20", "mode": "Train", "currency": "INR",
        "fare_amount": "145.00", "toll_amount": "0.00", "parking_amount": "20.00",
        "transfer_amount": "35.00", "fuel_amount": "0.00", "other_amount": "10.00",
        "passengers": 1, "duration_minutes": 95, "notes": "Intercity trip",
    }
