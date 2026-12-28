# Python API reference

The supported package is `tread_travel_route_expense_and_distance`.

```python
from tread_travel_route_expense_and_distance import JourneyService

service = JourneyService(db_path="data/tread.sqlite3")
journey = service.create({
    "origin": "Lucknow",
    "destination": "Kanpur",
    "distance_km": "82.5",
    "trip_date": "2026-12-20",
    "mode": "train",
    "currency": "INR",
    "fare_amount": "145.00",
    "parking_amount": "20.00",
})
print(journey["total_cost"])
```

## JourneyService

- `create(payload, actor="system")`: validate and persist one journey.
- `create_many(payloads, actor="system")`: validate the entire batch, then insert atomically.
- `get(journey_id)`: retrieve one record or raise `JourneyNotFoundError`.
- `list(origin=None, destination=None, mode=None, currency=None, start_date=None, end_date=None, limit=100, offset=0)`: filtered, paginated listing.
- `update(journey_id, payload, actor="system")`: replace journey details while retaining its identifier and creation timestamp.
- `delete(journey_id, actor="system")`: delete a journey and retain an audit event; returns `False` if it did not exist.
- `analytics()`: totals, category and mode spend, month-level spend, and average cost per kilometre, grouped by currency.
- `recurring_routes(minimum_trips=3)`: repeated origin/destination/mode groups.
- `audit_events(journey_id=None, limit=100)`: recent mutation events.
- `backup(destination)`: create an online SQLite backup.

Route alternatives can be compared with `compare_route_options`. CSV import and export are available from `tread_travel_route_expense_and_distance.io.csv_io`.

The old `ProjectService`, `create_record`, and `get_record` methods remain available for compatibility with the initial generic scaffold. New development should use `JourneyService`.
