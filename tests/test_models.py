"""Domain validation and exact-cost tests."""

from decimal import Decimal
import pytest

from tread_travel_route_expense_and_distance.models import Journey


def test_journey_normalizes_and_computes_exact_cost(journey_payload):
    journey = Journey.from_mapping(journey_payload)
    assert journey.mode == "train"
    assert journey.currency == "INR"
    assert journey.total_cost == Decimal("210.00")
    assert journey.cost_per_km == Decimal("2.5455")


@pytest.mark.parametrize("changes", [
    {"origin": " "}, {"distance_km": 0}, {"distance_km": "NaN"},
    {"fare_amount": -1}, {"fare_amount": "1.001"}, {"currency": "IN"},
    {"passengers": 0}, {"duration_minutes": -1}, {"trip_date": "20/12/2026"},
    {"surprise": "not accepted"},
])
def test_invalid_domain_input_is_rejected(journey_payload, changes):
    payload = dict(journey_payload)
    payload.update(changes)
    with pytest.raises(ValueError):
        Journey.from_mapping(payload)


def test_same_origin_and_destination_is_rejected(journey_payload):
    journey_payload["destination"] = journey_payload["origin"]
    with pytest.raises(ValueError, match="different"):
        Journey.from_mapping(journey_payload)
