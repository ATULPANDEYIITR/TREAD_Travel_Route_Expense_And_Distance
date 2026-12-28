"""Command-line smoke tests."""

from tread_travel_route_expense_and_distance.cli import main


def test_cli_add_and_summary(tmp_path, capsys):
    database = str(tmp_path / "cli.sqlite3")
    code = main([
        "--database", database, "add", "--origin", "A", "--destination", "B",
        "--distance-km", "10", "--date", "2026-12-20", "--mode", "walk",
        "--fare", "0", "--other", "5",
    ])
    assert code == 0
    assert '"total_cost": "5.00"' in capsys.readouterr().out
    code = main(["--database", database, "summary"])
    assert code == 0
    assert '"journey_count": 1' in capsys.readouterr().out
