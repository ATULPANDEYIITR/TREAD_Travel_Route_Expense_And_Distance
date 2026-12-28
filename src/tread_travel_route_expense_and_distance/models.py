"""Validated domain records for journeys and legacy project records."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation
from collections.abc import Mapping
from typing import Any
from uuid import uuid4
import re

CENT = Decimal("0.01")
COST_FIELDS = (
    "fare_amount", "toll_amount", "parking_amount",
    "transfer_amount", "fuel_amount", "other_amount",
)


def _money(value: Any, field_name: str) -> Decimal:
    if isinstance(value, bool):
        raise ValueError(f"{field_name} must be a non-negative amount")
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError(f"{field_name} must be a valid decimal amount") from None
    if not amount.is_finite() or amount < 0:
        raise ValueError(f"{field_name} must be finite and non-negative")
    if amount != amount.quantize(CENT):
        raise ValueError(f"{field_name} supports at most two decimal places")
    return amount.quantize(CENT)


def _distance(value: Any) -> Decimal:
    if isinstance(value, bool):
        raise ValueError("distance_km must be greater than zero")
    try:
        distance = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("distance_km must be a valid decimal number") from None
    if not distance.is_finite() or distance <= 0:
        raise ValueError("distance_km must be finite and greater than zero")
    return distance


def _required_text(value: Any, field_name: str, max_length: int = 120) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be text")
    normalized = " ".join(value.split())
    if not normalized:
        raise ValueError(f"{field_name} is required")
    if len(normalized) > max_length:
        raise ValueError(f"{field_name} must be at most {max_length} characters")
    return normalized


def _trip_date(value: Any) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if not isinstance(value, str):
        raise ValueError("trip_date must be an ISO date (YYYY-MM-DD)")
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise ValueError("trip_date must use ISO format YYYY-MM-DD") from None


@dataclass(frozen=True, slots=True)
class Journey:
    """A recorded one-way journey with a validated expense breakdown."""

    origin: str
    destination: str
    distance_km: Decimal
    trip_date: date
    mode: str
    currency: str = "INR"
    fare_amount: Decimal = Decimal("0.00")
    toll_amount: Decimal = Decimal("0.00")
    parking_amount: Decimal = Decimal("0.00")
    transfer_amount: Decimal = Decimal("0.00")
    fuel_amount: Decimal = Decimal("0.00")
    other_amount: Decimal = Decimal("0.00")
    passengers: int = 1
    duration_minutes: int | None = None
    notes: str = ""
    id: str = field(default_factory=lambda: str(uuid4()))
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def __post_init__(self) -> None:
        object.__setattr__(self, "origin", _required_text(self.origin, "origin"))
        object.__setattr__(self, "destination", _required_text(self.destination, "destination"))
        if self.origin.casefold() == self.destination.casefold():
            raise ValueError("origin and destination must be different")
        object.__setattr__(self, "distance_km", _distance(self.distance_km))
        object.__setattr__(self, "trip_date", _trip_date(self.trip_date))
        object.__setattr__(self, "mode", _required_text(self.mode, "mode", 40).casefold())
        currency = _required_text(self.currency, "currency", 3).upper()
        if not re.fullmatch(r"[A-Z]{3}", currency):
            raise ValueError("currency must be a three-letter ISO-style code")
        object.__setattr__(self, "currency", currency)
        for field_name in COST_FIELDS:
            object.__setattr__(self, field_name, _money(getattr(self, field_name), field_name))
        if isinstance(self.passengers, bool) or not isinstance(self.passengers, int) or self.passengers < 1:
            raise ValueError("passengers must be a positive integer")
        if self.duration_minutes is not None and (
            isinstance(self.duration_minutes, bool)
            or not isinstance(self.duration_minutes, int)
            or self.duration_minutes < 0
        ):
            raise ValueError("duration_minutes must be a non-negative integer or null")
        if not isinstance(self.notes, str) or len(self.notes) > 2000:
            raise ValueError("notes must be text of at most 2000 characters")
        if not isinstance(self.id, str) or not self.id.strip():
            raise ValueError("id must be a non-empty string")
        if not isinstance(self.created_at, str) or not self.created_at.strip():
            raise ValueError("created_at must be a non-empty ISO timestamp")

    @classmethod
    def from_mapping(cls, payload: Mapping[str, Any]) -> Journey:
        if not isinstance(payload, Mapping):
            raise ValueError("journey payload must be a mapping")
        allowed = {
            "origin", "destination", "distance_km", "trip_date", "mode", "currency",
            *COST_FIELDS, "passengers", "duration_minutes", "notes", "id", "created_at",
        }
        unknown = set(payload) - allowed
        if unknown:
            raise ValueError(f"unknown journey fields: {', '.join(sorted(unknown))}")
        required = {"origin", "destination", "distance_km", "trip_date", "mode"}
        missing = required - set(payload)
        if missing:
            raise ValueError(f"missing required journey fields: {', '.join(sorted(missing))}")
        return cls(**dict(payload))

    @property
    def total_cost(self) -> Decimal:
        return sum((getattr(self, name) for name in COST_FIELDS), Decimal("0.00"))

    @property
    def cost_per_km(self) -> Decimal:
        return (self.total_cost / self.distance_km).quantize(Decimal("0.0001"))

    def to_dict(self) -> dict[str, Any]:
        result: dict[str, Any] = {
            "id": self.id, "origin": self.origin, "destination": self.destination,
            "distance_km": format(self.distance_km, "f"), "trip_date": self.trip_date.isoformat(),
            "mode": self.mode, "currency": self.currency, "passengers": self.passengers,
            "duration_minutes": self.duration_minutes, "notes": self.notes, "created_at": self.created_at,
        }
        result.update({name: format(getattr(self, name), "f") for name in COST_FIELDS})
        result["total_cost"] = format(self.total_cost, "f")
        result["cost_per_km"] = format(self.cost_per_km, "f")
        return result


@dataclass
class ProjectRecord:
    """Backward-compatible generic record used by the original scaffold API."""

    data: dict[str, Any]
    id: str = field(default_factory=lambda: str(uuid4()))
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def __post_init__(self) -> None:
        if not isinstance(self.data, dict) or not self.data:
            raise ValueError("data must be a non-empty dictionary")
        self.data = dict(self.data)
