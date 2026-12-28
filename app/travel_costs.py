"""Compatibility imports for travel-cost domain calculations."""

from tread_travel_route_expense_and_distance.models import COST_FIELDS, Journey


def calculate_total_cost(payload: dict) -> str:
    """Return the validated sum of the six supported expense categories."""
    journey = Journey.from_mapping(payload)
    return format(journey.total_cost, "f")


__all__ = ["COST_FIELDS", "Journey", "calculate_total_cost"]
