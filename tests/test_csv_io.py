"""CSV import/export tests, including spreadsheet formula neutralization."""

import csv

from tread_travel_route_expense_and_distance.io.csv_io import export_journeys_csv, import_journeys_csv


def test_csv_round_trip(service, journey_payload, tmp_path):
    service.create(journey_payload)
    output = export_journeys_csv(service, tmp_path / "journeys.csv")
    new_service = type(service)(db_path=tmp_path / "imported.sqlite3")
    assert import_journeys_csv(new_service, output) == 1
    assert new_service.list()[0]["total_cost"] == "210.00"


def test_export_neutralizes_spreadsheet_formulas(service, journey_payload, tmp_path):
    service.create(dict(journey_payload, origin='=HYPERLINK("https://example.invalid")'))
    output = export_journeys_csv(service, tmp_path / "safe.csv")
    with output.open(newline="", encoding="utf-8") as handle:
        row = next(csv.DictReader(handle))
    assert row["origin"].startswith("'=")
