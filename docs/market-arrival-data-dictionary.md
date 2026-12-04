# Market-arrival candidate data dictionary

This contract describes unpersisted candidates produced by [market_arrival_extract.py](../backend/agriintel/market_arrival_extract.py) for Table 20 cereals only. It is not a database schema and does not authorize persistence.

| Field | Meaning | Source handling |
|---|---|---|
| `candidate_id` | Stable local candidate key | Derived from source period, physical page, row and column; not a research-record ID |
| `source_id` | Existing source registry identifier | Fixed to the Rajasthan 2022-23 publication |
| `source_sha256` | Source fingerprint | Must equal the verified publication hash |
| `reference_period` | Published statistical period | `2022-23`; not a daily date |
| `state` | Published state scope | `Rajasthan` |
| `original_district_label` | District/total label exactly as published | Preserves labels such as `S.MADHOPUR`; no current-boundary remapping |
| `normalized_district_label` | Whitespace-normalized label | Cosmetic normalization only; not geographic reconciliation |
| `historical_geographic_scope` | Interpretation boundary | States that labels are historical 2022-23 publication labels |
| `original_commodity_label` | Source column label | Preserves six individual cereals and the published `TOTAL` column |
| `normalized_commodity_label` | Conservative machine label | Lowercase underscore form; no synonym or variety mapping |
| `commodity_aggregation_level` | Individual vs published aggregate | `individual` for six commodities; `published_total` for `TOTAL` |
| `statistical_measure` | Measure represented | `market_arrivals` |
| `original_numeric_value` | Source cell text | Preserved before parsing; blank/unresolved markers remain distinguishable |
| `parsed_decimal_value` | Exact parsed value | `Decimal`; null for unresolved markers; no rounding |
| `original_measurement_unit` | Source unit text | `In Quintals` |
| `normalized_unit` | Conservative unit code | `quintal`; no conversion performed |
| `geographic_aggregation_level` | Row scope | `district` or `state`; state row is kept separate |
| `table_identifier` | Audited table/section identifier | `table_20_cereals` |
| `table_title` | Published table title | `MARKET ARRIVALS OF AGRICULTURAL PRODUCE` |
| `section_title` | Published section | `CEREALS` |
| `physical_pdf_page` | One-based physical PDF page | 153 |
| `printed_page` | Printed page shown in document | 97 |
| `row_locator` | Human-readable row evidence | Includes physical page, printed page, row number and label |
| `column_locator` | Human-readable column evidence | Includes Table 20 section and exact column label |
| `extraction_warnings` | Cell-level parser warnings | Includes unresolved numeric marker warnings |
| `quality_issues` | Review issues | Reserved for explicit source/quality findings; not silently discarded |

The contract intentionally has no market-yard ID, daily date, minimum/maximum/modal price, currency, variety, grade, current district ID, or human-verification status. Those fields are unsupported by this source section.

## Persisted fields added in 12D.2B

The separate `market_arrivals` table adds an observation ID, shared `source_id`, domain-specific `import_run_id`, `source_sha256`, `logical_cell_key`, `raw_values`, `review_status`, `claim_sha256`, and `created_at`. `market_arrival_import_runs` records input fingerprint, record/inserted/skipped/conflicting counts and import timestamp. These are persistence-audit fields, not new scientific measurements.
