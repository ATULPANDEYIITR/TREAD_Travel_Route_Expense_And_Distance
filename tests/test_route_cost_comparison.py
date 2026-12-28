"""Route comparison business-rule tests."""

from decimal import Decimal
import pytest

from tread_travel_route_expense_and_distance.services.route_cost_comparison import (
    RouteOption, compare_route_options,
)


def test_options_are_ranked_by_cost_and_report_savings():
    result = compare_route_options([
        RouteOption("Express bus", Decimal("90"), Decimal("220"), duration_minutes=80),
        RouteOption("Train", Decimal("82"), Decimal("145"), duration_minutes=95),
        RouteOption("Taxi", Decimal("85"), Decimal("950"), duration_minutes=75),
    ])
    assert result[0]["name"] == "Train"
    assert result[0]["is_cheapest"] is True
    assert result[2]["savings_vs_option"] == "805.00"


def test_route_comparison_rejects_mixed_currencies():
    with pytest.raises(ValueError, match="same currency"):
        compare_route_options([
            {"name": "A", "distance_km": 2, "total_cost": 10, "currency": "INR"},
            {"name": "B", "distance_km": 3, "total_cost": 5, "currency": "USD"},
        ])


def test_route_comparison_needs_two_options():
    with pytest.raises(ValueError):
        compare_route_options([{"name": "Only", "distance_km": 2, "total_cost": 10}])
