# Market data dictionary — proposed, not implemented

This dictionary describes a future evidence-first market domain. It is adapted to the observed RajKisan JSON, Rajasthan mandi directory and Rajasthan Agricultural Statistics Table 20. It does not create or imply a database schema.

## Agricultural market reference

| Field | Type | Meaning and safeguard |
|---|---|---|
| `source_id` | string | Registered source identity. |
| `source_record_id` | string/null | Stable source identifier, if the source supplies one. Never fabricate from a display name without documenting the derivation. |
| `original_market_name` | string | Exact source label such as `KHAIRTHAL` or a Hindi directory label. |
| `normalized_market_name` | string/null | Reviewable comparison label; original is always retained. |
| `market_level` | enum | `main_apmc`, `sub_market_yard`, `private_market_yard`, `cooperative_yard`, `unknown`. |
| `state` | string | Source state label. |
| `original_district_name` | string/null | District only when explicitly supplied or supported by reviewed mapping evidence. |
| `normalized_district_name` | string/null | Comparison label with historical boundary caveat. |
| `market_location_text` | string/null | Source location/address text; do not expose unnecessary contact information. |
| `official_source_reference` | string | URL/file identity and evidence locator. |
| `review_status` | enum | `discovered`, `extracted`, `normalized`, `cross_checked`, `human_verified`, `needs_review`, `rejected`. |

## Market observation

| Field | Type | Meaning and safeguard |
|---|---|---|
| `market_id` | reference | Reviewed market reference, not a guessed district key. |
| `original_commodity_name` | string | Exact source value, including bilingual text or spelling. |
| `normalized_commodity_name` | string/null | Reviewable normalized value; no silent merging of labels. |
| `original_variety` / `normalized_variety` | string/null | Variety retained separately from commodity. |
| `original_grade` / `normalized_grade` | string/null | Grade retained separately; absence is not “standard grade”. |
| `reporting_date` | date/null | Date explicitly represented by the source. `latestTransactionDate` must not be treated as a publication date without documentation. |
| `minimum_price` / `maximum_price` / `modal_price` | decimal/null | Raw price strings and parsed decimals stored separately. Modal is not average. |
| `currency` | string/null | Required before production comparison; RajKisan payload did not state it. |
| `price_unit` | string/null | Preserve source token such as `Qui`; do not expand or assume rupees/quintal without evidence. |
| `arrival_quantity` | decimal/null | Raw arrival value and normalized value kept separate. `0`, missing and not reported remain distinct. |
| `arrival_unit` | string/null | Required; not present in the RajKisan payload. |
| `traded_quantity` | decimal/null | Separate from arrivals; RajKisan exposes `totalSoldQty`. |
| `traded_unit` | string/null | Required before interpretation. |
| `original_values` | JSON | Complete source fields for the observation. |
| `evidence_locator` | JSON | URL, endpoint, retrieval timestamp, page/table/row or response key. |
| `source_sha256` | string | Fingerprint of the acquired source artifact/response. |
| `quality_issues` | list | Duplicate, missing unit, invalid range, ambiguous date, geographic mapping and other review flags. |
| `review_status` | enum | Evidence lifecycle state; model output is never verification. |

## Historical aggregate arrival record

The Rajasthan PDF Table 20 requires a distinct representation because it has district rows, annual reference period `2022-23`, commodity columns and unit `(In Quintals)`, but no market-yard identifier or daily date. It must not be coerced into the daily `Market Observation` shape without preserving `aggregation_level=annual_district` and the table/page locator.

## Required invariants

- `minimum_price <= modal_price <= maximum_price` is a validation flag, not a correction rule.
- Price and arrival units are mandatory for analytical use but may remain unresolved at extraction time.
- Commodity, variety, grade, market, date, currency and units must match before comparison.
- Missing market reports are not evidence of no trade.
- Historical records must carry their reference period and freshness boundary.
