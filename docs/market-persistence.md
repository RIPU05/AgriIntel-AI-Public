# Guarded market-arrival persistence

Persistence is implemented in [market_persistence.py](../backend/agriintel/market_persistence.py) and is disabled by default.

## Required gates

`persist_market_arrivals()` requires explicit persistence and source-use authorization, both market tables already installed by the explicit migration, a SQLite session bound to the approved target, matching source provenance, the supported Rajasthan fingerprint when the registered Rajasthan source ID is used, the audited reference period/unit/statistical measure, and evidence locators.

The service does not download documents, normalize unsupported fields, create tables, mark records human-verified or write to the genuine database.

## Claim identity and replay

The exact claim hash includes the logical source cell, source fingerprint, original numeric value and normalized unit. The logical cell key includes source, reference period, table, physical page, row locator, column locator and statistical measure.

- Exact claim repeated: skipped.
- Same source/input fingerprint repeated: the existing import run is returned without new rows.
- Different value at the same logical source cell: preserved as a second claim with `conflicting_claim_at_same_logical_source_location` and `needs_review` status.
- Independent source identity: retained separately through `source_id` and source fingerprint.

Writes occur in one transaction. Validation failures occur before the transaction; database exceptions roll back the import and leave no partial run. Return values report inserted, skipped and conflicting counts.

## Synthetic validation

Temporary SQLite databases cover missing schema, explicit migration, backup, idempotency, source validation, exact replay, conflicting claims, rollback, Decimal round-trip, literal zero and the no-write default. No genuine candidate cells are used by these tests.
