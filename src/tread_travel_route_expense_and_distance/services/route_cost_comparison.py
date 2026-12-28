"""Cost comparison for route alternatives using caller-supplied observations."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from collections.abc import Iterable, Mapping
from typing import Any


@dataclass(frozen=True, slots=True)
class RouteOption:
    name: str
    distance_km: Decimal
    total_cost: Decimal
    currency: str = "INR"
    duration_minutes: int | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name.strip() or len(self.name.strip()) > 120:
            raise ValueError("route option name must be non-empty text of at most 120 characters")
        object.__setattr__(self, "name", " ".join(self.name.split()))
        for field_name in ("distance_km", "total_cost"):
            raw = getattr(self, field_name)
            if isinstance(raw, bool):
                raise ValueError(f"{field_name} must be numeric")
            try:
                value = Decimal(str(raw))
            except (InvalidOperation, ValueError, TypeError):
                raise ValueError(f"{field_name} must be numeric") from None
            if not value.is_finite() or value < 0 or (field_name == "distance_km" and value == 0):
                raise ValueError(f"{field_name} must be finite and non-negative")
            if field_name == "total_cost" and value != value.quantize(Decimal("0.01")):
                raise ValueError("total_cost supports at most two decimal places")
            object.__setattr__(self, field_name, value)
        if not isinstance(self.currency, str) or len(self.currency) != 3 or not self.currency.isalpha():
            raise ValueError("currency must be a three-letter code")
        object.__setattr__(self, "currency", self.currency.upper())
        if self.duration_minutes is not None and (
            isinstance(self.duration_minutes, bool) or not isinstance(self.duration_minutes, int)
            or self.duration_minutes < 0
        ):
            raise ValueError("duration_minutes must be a non-negative integer or null")

    @classmethod
    def from_mapping(cls, value: Mapping[str, Any]) -> RouteOption:
        if not isinstance(value, Mapping):
            raise ValueError("route option must be a mapping")
        total = value.get("total_cost")
        if total is None:
            total = sum((Decimal(str(value.get(key, 0))) for key in (
                "fare_amount", "toll_amount", "parking_amount", "transfer_amount", "fuel_amount", "other_amount"
            )), Decimal("0"))
        return cls(
            name=value.get("name") or value.get("route_name") or "",
            distance_km=value.get("distance_km"),
            total_cost=total,
            currency=value.get("currency", "INR"),
            duration_minutes=value.get("duration_minutes"),
        )


def compare_route_options(options: Iterable[RouteOption | Mapping[str, Any]]) -> list[dict[str, Any]]:
    candidates = [item if isinstance(item, RouteOption) else RouteOption.from_mapping(item) for item in options]
    if len(candidates) < 2:
        raise ValueError("at least two route options are required")
    currencies = {item.currency for item in candidates}
    if len(currencies) != 1:
        raise ValueError("route options must use the same currency for a valid comparison")
    candidates.sort(key=lambda item: (
        item.total_cost,
        item.duration_minutes if item.duration_minutes is not None else 10**9,
        item.name.casefold(),
    ))
    cheapest = candidates[0].total_cost
    return [
        {
            "rank": index,
            "name": item.name,
            "distance_km": format(item.distance_km, "f"),
            "total_cost": format(item.total_cost, ".2f"),
            "cost_per_km": format(item.total_cost / item.distance_km, ".4f"),
            "currency": item.currency,
            "duration_minutes": item.duration_minutes,
            "savings_vs_option": format(item.total_cost - cheapest, ".2f"),
            "is_cheapest": index == 1,
        }
        for index, item in enumerate(candidates, start=1)
    ]
