"""Deterministic spending, transport-mode, and monthly commute analytics."""

from __future__ import annotations

from collections import defaultdict
from decimal import Decimal
from typing import Iterable

from ..models import COST_FIELDS, Journey


def summarize_journeys(journeys: Iterable[Journey]) -> dict:
    items = list(journeys)
    spend_by_currency: dict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))
    distance_by_currency: dict[str, Decimal] = defaultdict(lambda: Decimal("0"))
    mode_totals: dict[tuple[str, str], Decimal] = defaultdict(lambda: Decimal("0.00"))
    category_totals: dict[tuple[str, str], Decimal] = defaultdict(lambda: Decimal("0.00"))
    monthly_totals: dict[tuple[str, str], Decimal] = defaultdict(lambda: Decimal("0.00"))
    route_counts: dict[tuple[str, str, str], int] = defaultdict(int)

    for journey in items:
        currency = journey.currency
        spend_by_currency[currency] += journey.total_cost
        distance_by_currency[currency] += journey.distance_km
        mode_totals[(journey.mode, currency)] += journey.total_cost
        monthly_totals[(journey.trip_date.strftime("%Y-%m"), currency)] += journey.total_cost
        route_counts[(journey.origin.casefold(), journey.destination.casefold(), journey.mode)] += 1
        for field_name in COST_FIELDS:
            category = field_name.removesuffix("_amount")
            category_totals[(category, currency)] += getattr(journey, field_name)

    average_cost_per_km = {
        currency: format((spend_by_currency[currency] / distance).quantize(Decimal("0.0001")), "f")
        for currency, distance in distance_by_currency.items() if distance > 0
    }
    return {
        "journey_count": len(items),
        "total_distance_km": format(sum((j.distance_km for j in items), Decimal("0")), "f"),
        "total_spend_by_currency": {key: format(value, "f") for key, value in sorted(spend_by_currency.items())},
        "average_cost_per_km_by_currency": dict(sorted(average_cost_per_km.items())),
        "mode_spend": [
            {"mode": key[0], "currency": key[1], "total_cost": format(value, "f")}
            for key, value in sorted(mode_totals.items())
        ],
        "category_spend": [
            {"category": key[0], "currency": key[1], "total_cost": format(value, "f")}
            for key, value in sorted(category_totals.items())
        ],
        "monthly_spend": [
            {"month": key[0], "currency": key[1], "total_cost": format(value, "f")}
            for key, value in sorted(monthly_totals.items())
        ],
        "distinct_route_mode_groups": len(route_counts),
    }
