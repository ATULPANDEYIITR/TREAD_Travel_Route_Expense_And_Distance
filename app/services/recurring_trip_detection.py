"""recurring_trip_detection module for TREAD_Travel_Route_Expense_And_Distance.

Project purpose: Records the real cost of recurring journeys, including fares, tolls, parking and transfers, helping commuters compare practical travel options over time.

This module is an extension point for the domain capability represented by
its filename. Keep business rules here and expose stable functions to the
service layer. Validate inputs at module boundaries.
"""
from __future__ import annotations

def validate_payload(payload: dict) -> dict:
    """Return a defensive copy of a non-empty mapping."""
    if not isinstance(payload, dict) or not payload:
        raise ValueError("payload must be a non-empty dictionary")
    return dict(payload)

def health_check() -> dict:
    """Return a minimal status response."""
    return {"module": "recurring_trip_detection", "status": "ok"}
