"""Analytics tests use deterministic recorded journey data."""


def test_summary_groups_spending_by_month_mode_and_category(service, journey_payload):
    service.create(journey_payload)
    second = dict(journey_payload, trip_date="2026-12-21", mode="train", fare_amount="100.00")
    service.create(second)
    report = service.analytics()
    assert report["journey_count"] == 2
    assert report["total_spend_by_currency"] == {"INR": "375.00"}
    assert report["monthly_spend"] == [{"month": "2026-12", "currency": "INR", "total_cost": "375.00"}]
    fare = next(row for row in report["category_spend"] if row["category"] == "fare")
    assert fare["total_cost"] == "245.00"
