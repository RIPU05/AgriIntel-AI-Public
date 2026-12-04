# Market database architecture

Milestone 12D.2B adds a separate, guarded persistence architecture for the bounded historical market-arrival contract. It does not migrate the genuine database automatically and does not implement the Market Intelligence frontend.

## Domain boundary

`market_arrivals` stores annual district-level market arrivals from Rajasthan Agricultural Statistics 2022-23, Table 20, cereals, physical page 153 / printed page 97. These are not daily mandi prices, market-yard observations, crop production, or farm-harvest prices. The model intentionally has no price, currency, variety, grade, market-yard ID or daily reporting date.

## Tables

- `sources`: shared source identity. A market extraction reuses the existing Rajasthan PDF source identity rather than creating a duplicate document source.
- `market_arrival_import_runs`: domain-specific import audit with source, input fingerprint, counts and conflict count.
- `market_arrivals`: one source-backed statistical cell per persisted claim.

Each arrival references `sources` and its market import run. `claim_sha256` uniquely identifies an exact source-backed claim. `logical_cell_key` identifies the source location and statistical identity without the value, allowing a changed value at the same location to survive as a conflict instead of overwriting the prior claim.

## Precision and aggregation

Original numeric strings are retained alongside SQLAlchemy `Numeric(20,4)` Decimal values. Literal zero remains `0`; unresolved markers remain null with warnings. District rows, published state totals, individual commodities and the published `TOTAL` category are represented separately. Default research queries return district rows only. The API never sums individual commodities into `TOTAL` and never mixes state totals into ordinary district statistics.

## Startup and migration

Normal `initialize()` excludes `market_arrivals` and `market_arrival_import_runs`, just as it excludes `crop_statistics`. The explicit migration is implemented in [market_migration.py](../backend/agriintel/market_migration.py), makes a timestamped SQLite backup before changing a file, preserves existing tables, checks foreign keys and is idempotent.

Safe command for an approved synthetic or separately authorized target only:

```powershell
& .\.venv\Scripts\python.exe -m agriintel.market_migration --database C:\path\to\approved-market-test.sqlite3
```

There is no default target. Do not substitute `data/local/agriintel.sqlite3` for this milestone.

## Restrictions

The genuine Rajasthan PDF rights remain unresolved for redistribution. No genuine market candidates were persisted during this milestone. No original PDF, genuine workbook, test database, credentials, RajKisan artifact or private extracted value is tracked.
