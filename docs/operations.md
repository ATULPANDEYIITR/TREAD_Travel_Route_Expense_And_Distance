# Operations guide

## Install

Python 3.10 or newer is required. From the repository root:

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
pytest
```

## Database location

The default database is `data/tread.sqlite3`. Set `TREAD_DATABASE_PATH` or pass `--database` to the CLI to select another path. Protect the database file and its containing directory because journey records may reveal travel patterns. The database is local storage, not an authenticated multi-user service.

## CLI

```bash
tread add --origin Lucknow --destination Kanpur --distance-km 82.5 --date 2026-12-20 --mode train --fare 145 --parking 20
tread list --mode train
tread summary
tread recurring --minimum-trips 3
tread export-csv exports/journeys.csv
tread backup backups/tread.sqlite3
```

The same commands can be run with `python -m tread_travel_route_expense_and_distance`.

## Backup and restore

Run `tread backup <destination>` to create a consistent SQLite online backup. Keep backups outside the live database directory, apply the same filesystem access controls, and periodically test restore by opening the backup with TREAD. A backup is only useful if its restore path has been tested.

## Logging and audit

The current audit trail records journey creation, update, and deletion with actor labels and a limited event payload. CLI writes use actor `cli`; CSV import uses `csv-import`; library callers default to `system` and may supply their own actor label. Do not place secrets or sensitive personal data in actor labels or notes.

## Production boundary

Before exposing TREAD to multiple users or the public internet, add an authenticated HTTP adapter, authorization policy, request limits, encrypted transport, managed secret storage, monitored backups, retention controls, and a deployment architecture appropriate to the expected load. None is claimed to be implemented by this local-first release.
