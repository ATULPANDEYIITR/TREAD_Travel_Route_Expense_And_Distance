"""Optional fare-provider contract validation tests."""

from decimal import Decimal
import pytest

from app.integrations.transit_fares import FareQuote


def test_fare_quote_normalizes_currency_and_decimal():
    quote = FareQuote("Official provider", Decimal("25.00"), "inr", "2026-12-28T00:00:00+00:00")
    assert quote.currency == "INR"
    assert quote.amount == Decimal("25.00")


@pytest.mark.parametrize("amount", ["NaN", -1, "1.001"])
def test_invalid_fare_quote_amount_is_rejected(amount):
    with pytest.raises(ValueError):
        FareQuote("provider", Decimal(str(amount)), "INR", "2026-12-28T00:00:00+00:00")
