# TREAD architecture

## Scope

TREAD is a local-first Python journey ledger and travel-cost engine. The repository does not contain a web frontend, HTTP server, hosted database, or live transit provider. The stable framework-neutral API facade and CLI support future adapters without coupling the domain to a web framework.

## Layers

1. **Domain** (`models.py`): immutable `Journey` records, ISO dates, validated distances, currency codes, and decimal expense values.
2. **Application** (`journeys.py`): journey creation, retrieval, filtering, updates, deletion, analytics, recurring-trip use cases, and backups.
3. **Persistence** (`persistence/`): SQLite schema versioning, parameterized queries, atomic writes, indexes, and online backups.
4. **Business services** (`services/`, `analytics/`): route comparison, recurring-route detection, and spending aggregation.
5. **Adapters** (`api.py`, `cli.py`, `io/`): framework-neutral Python functions, terminal commands, and CSV interchange.

## Data model

A journey stores origin, destination, distance in kilometres, travel date, mode, ISO-style currency code, passengers, optional duration, notes, and six expense categories: fare, toll, parking, transfer, fuel, and other. All monetary values are represented as `Decimal` in Python and text in SQLite to avoid binary floating-point rounding. Reports aggregate spend separately by currency; TREAD never silently converts currencies.

## Persistence and transactions

The database starts at schema version 1. `SQLiteDatabase` applies idempotent migrations, enables foreign keys and a busy timeout, and uses WAL journaling. Repository writes use `BEGIN IMMEDIATE`; batch imports validate all domain records before inserting them in one transaction. Journey mutation audit events are written in the same transaction as the corresponding data change.

## Extension boundaries

`FareQuoteProvider` is a protocol only. No transit API is bundled and no fares are fetched automatically. A future provider adapter must use a real documented data source, retain quote timestamp and provider attribution, respect licensing, and handle stale or unavailable quotes explicitly.

A future HTTP service can wrap `api.py` with authentication, authorization, request throttling, and deployment-specific configuration. Those controls are not implied by the local CLI or library facade.
