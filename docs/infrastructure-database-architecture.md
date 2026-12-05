# Infrastructure database architecture

Milestone 12D.4C adds four tables behind an explicit migration: `infrastructure_import_runs`, `infrastructure_warehouses`, `infrastructure_cold_storage_statistics` and `infrastructure_projects`. They reference the existing `sources` table and keep warehouse directory observations, historical cold-storage statistics and development projects separate.

The tables are excluded from normal `initialize()` startup. Warehouse rows are directory leads, cold-storage rows are statistics at their reported geographic level, and projects are not operational facilities. Each row retains raw values, normalized fields where supported, source fingerprint, import-run identity, evidence locator, quality issues, review status and deterministic claim hash.

Numeric values use original text plus exact normalized text columns. No SQLite `Numeric` conversion is used for infrastructure values. The supported persistence precision is at most 20 significant digits and 4 fractional digits; unsupported values are rejected.

The genuine database remains without infrastructure tables. No genuine source identity or record is inserted by the synthetic-only persistence gate.
