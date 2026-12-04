# Market arrivals research API

Milestone 12D.2B adds read-only routes under `/api/v1/markets`; Milestone 12D.3 consumes them through the Market Intelligence workspace. The API remains read-only for the frontend.

## Endpoints

| Route | Behavior |
|---|---|
| `GET /api/v1/markets/readiness` | Reports missing, empty, synthetic, restricted or incompatible market-schema state |
| `GET /api/v1/markets/arrivals` | Bounded, stable-ID paginated observations; district geography is the default |
| `GET /api/v1/markets/arrivals/{id}` | One persisted observation |
| `GET /api/v1/markets/arrivals/{id}/evidence` | Same observation with complete provenance fields |
| `GET /api/v1/markets/districts` | Distinct district labels from district observations |
| `GET /api/v1/markets/commodities` | Distinct commodity/category labels from district observations |
| `GET /api/v1/markets/statistics` | Deterministic coverage, unresolved values, review counts and compatible district/state comparisons |
| `GET /api/v1/markets/published-totals` | Published state-total observations only |

## Filters

Arrivals and statistics validate `district`, `commodity`/`category`, `reference_period`, `unit`, `statistical_measure`, `source_id`, `geography`, `category_level`, `review_status`, `limit` and `offset`. Pagination is bounded to 200 rows and sorted by persisted observation ID. `geography` supports `district`, `state` and `all`; `category_level` supports `individual`, `combined` and `all`.

Ordinary district queries exclude state totals. Combined values remain distinct from individual commodities. Invalid competing commodity/category filters and unsupported category combinations return 422.

## Response provenance

Observation responses include source identity and URL, fingerprint, original and normalized district/commodity labels, historical scope, original and parsed numeric values, original and normalized unit, period, geographic and commodity aggregation levels, table/section, physical and printed pages, row/column locators, warnings, quality issues and review status. Server filesystem paths and restricted source documents are never returned.

## Readiness

The genuine unmigrated database returns `market_schema_not_installed` and market observation routes return 503. A migrated empty target returns `empty`; a synthetic source returns `synthetic_test_dataset`; Rajasthan source rows are treated as `restricted_dataset_access` while redistribution rights remain unresolved. No state creates missing tables or substitutes synthetic records automatically.

Statistics are historical annual-arrival summaries only. They do not provide current trading activity, price analytics, supply-demand estimates, marketed-surplus ratios or crop-production comparisons.

## Integrity safeguards

Persisted exact decimal text is used for API display, statistics and published-total comparisons when available; the SQLite numeric compatibility column is not trusted for high-precision arithmetic. Comparisons are withheld when duplicate logical cells or same-source conflicting claims make a deterministic sum unsafe, and the response carries a limitation for human review. Synthetic browser fixtures use fictional source metadata and remain in an ignored database outside the genuine preview.
