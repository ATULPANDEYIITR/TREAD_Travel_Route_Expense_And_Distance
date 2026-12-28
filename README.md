# TREAD | Travel Route, Expense and Distance

TREAD is a local-first Python journey ledger for recording trip distance and the real cost of travel. It helps compare route alternatives, understand recurring commute patterns, and review spending over time without inventing external fare data.

## What is implemented

- Validated journey records with date, route, transport mode, distance, passengers, optional duration, and six expense categories.
- Decimal-based monetary calculations and currency-separated reporting.
- Durable SQLite storage with schema versioning, indexes, atomic batch writes, and online backup.
- Journey create/read/list/update/delete use cases and mutation audit events.
- Route option ranking by total cost, cost per kilometre, duration tie-break, and savings versus the cheapest option.
- Recurring commute detection by origin, destination, and mode.
- Monthly, transport-mode, category, distance, and cost-per-kilometre analytics.
- Validated CSV import and spreadsheet-safe CSV export.
- Command-line interface and framework-neutral Python API facade.
- Automated domain, persistence, analytics, CSV, CLI, and API tests.

## Requirements

- Python 3.10 or newer.
- Runtime uses the Python standard library. Development tools are installed with the `dev` extra.

## Install and test

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
pytest
ruff check .
```

## Quick start

```bash
tread add --origin Lucknow --destination Kanpur --distance-km 82.5 --date 2026-12-20 --mode train --fare 145 --parking 20
tread list --mode train
tread summary
tread recurring --minimum-trips 3
tread export-csv exports/journeys.csv
tread backup backups/tread.sqlite3
```

The equivalent module entry point is `python -m tread_travel_route_expense_and_distance`. The default database path is `data/tread.sqlite3`; override it with `TREAD_DATABASE_PATH` or the global `--database` CLI option.

## Python usage

```python
from tread_travel_route_expense_and_distance import JourneyService

service = JourneyService(db_path="data/tread.sqlite3")
record = service.create({
    "origin": "Lucknow",
    "destination": "Kanpur",
    "distance_km": "82.5",
    "trip_date": "2026-12-20",
    "mode": "train",
    "currency": "INR",
    "fare_amount": "145.00",
    "parking_amount": "20.00",
})
print(record["total_cost"])
```

See [API documentation](docs/api.md), [architecture](docs/architecture.md), [operations](docs/operations.md), [security notes](docs/security.md), and [the data dictionary](docs/data-model.md).

## Architecture and limitations

TREAD is currently a Python library and local CLI backed by SQLite. It does not yet include a frontend, hosted HTTP server, multi-user authentication, managed cloud database, route-mapping provider, or live transit-fare integration. The fare-provider protocol is an extension contract, not a functioning third-party integration. Currency totals are never mixed or silently converted.

## License

MIT. See [LICENSE](LICENSE).
