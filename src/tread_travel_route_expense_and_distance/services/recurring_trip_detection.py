"""Identify repeated origin/destination/mode patterns from recorded journeys."""

from __future__ import annotations

from collections import defaultdict
from decimal import Decimal
from collections.abc import Iterable

from ..models import Journey


def detect_recurring_trips(journeys: Iterable[Journey], minimum_trips: int = 3) -> list[dict]:
    if isinstance(minimum_trips, bool) or not isinstance(minimum_trips, int) or minimum_trips < 2:
        raise ValueError("minimum_trips must be an integer of at least 2")
    groups: dict[tuple[str, str, str], list[Journey]] = defaultdict(list)
    for journey in journeys:
        key = (journey.origin.casefold(), journey.destination.casefold(), journey.mode)
        groups[key].append(journey)

    result = []
    for trips in groups.values():
        if len(trips) < minimum_trips:
            continue
        spend: dict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))
        counts: dict[str, int] = defaultdict(int)
        for trip in trips:
            spend[trip.currency] += trip.total_cost
            counts[trip.currency] += 1
        result.append({
            "origin": trips[0].origin,
            "destination": trips[0].destination,
            "mode": trips[0].mode,
            "trip_count": len(trips),
            "average_distance_km": format(
                sum((trip.distance_km for trip in trips), Decimal("0")) / len(trips), ".3f"
            ),
            "average_cost_by_currency": {
                currency: format(total / counts[currency], ".2f")
                for currency, total in sorted(spend.items())
            },
            "first_trip_date": min(trip.trip_date for trip in trips).isoformat(),
            "last_trip_date": max(trip.trip_date for trip in trips).isoformat(),
        })
    return sorted(
        result,
        key=lambda item: (-item["trip_count"], item["origin"].casefold(), item["destination"].casefold()),
    )
