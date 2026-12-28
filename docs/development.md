# Developer workflow

1. Create and activate a virtual environment with Python 3.10 or newer.
2. Install development extras with `python -m pip install -e ".[dev]"`.
3. Run `pytest --cov=tread_travel_route_expense_and_distance --cov-report=term-missing`.
4. Run `ruff check .` before opening a pull request.
5. Add schema changes as a new numbered migration in `persistence/database.py`; never silently edit an already applied migration for deployed databases.
6. Add or update domain, repository, and API tests for each new use case.
7. Document data retention, privacy, external provider terms, and backup/restore behavior when adding integrations.

The CI workflow tests Python 3.10 through 3.13 and runs a dependency vulnerability audit. The CI workflow is a verification gate, not proof of deployment readiness.
