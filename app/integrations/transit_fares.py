"""Provider contract for optional fare integrations; no live provider is bundled."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from typing import Protocol


@dataclass(frozen=True, slots=True)
class FareQuote:
    provider: str
    amount: Decimal
    currency: str
    quoted_at: str

    def __post_init__(self) -> None:
        if not isinstance(self.provider, str) or not self.provider.strip():
            raise ValueError("provider is required")
        try:
            amount = Decimal(str(self.amount))
        except (InvalidOperation, ValueError, TypeError):
            raise ValueError("fare amount must be numeric") from None
        if not amount.is_finite() or amount < 0 or amount != amount.quantize(Decimal("0.01")):
            raise ValueError("fare amount must be finite, non-negative, and have at most two decimals")
        object.__setattr__(self, "amount", amount.quantize(Decimal("0.01")))
        if not isinstance(self.currency, str) or len(self.currency) != 3 or not self.currency.isalpha():
            raise ValueError("currency must be a three-letter code")
        object.__setattr__(self, "currency", self.currency.upper())


class FareQuoteProvider(Protocol):
    """Implement this protocol when connecting a real, licensed fare source."""

    def quote(self, origin: str, destination: str, mode: str, travel_date: date) -> FareQuote | None:
        """Return a provider-backed quote or None when the route is unsupported."""
