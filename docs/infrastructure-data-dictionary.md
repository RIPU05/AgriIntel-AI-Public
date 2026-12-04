# Infrastructure data dictionary proposal

This is a proposal derived from the observed source structures. It is not an implemented schema and contains no infrastructure records.

## Facility record

| Field | Meaning and rule |
|---|---|
| `source_id` | Registered source identity. Required. |
| `source_facility_id` | Official stable facility/warehouse identifier when actually present; do not use a local row number as a stable cross-source identity. |
| `original_facility_name` | Name exactly as published. |
| `facility_classification` | Source classification such as warehouse, cold store, packhouse or collection centre; never inferred from a project title alone. |
| `state` / `original_district_label` | Published administrative labels. Preserve historical spelling and boundaries. |
| `facility_location_text` | Facility location/address as published; distinguish from office or contact address. |
| `registration_status` | Registered/approved/listed only when the source explicitly states it. |
| `operational_status` | Operational/completed/under implementation/etc. with source-specific meaning and evidence. |
| `reference_period` | Publication, survey or status date. |
| `source_locator` | Page/table/row/URL locator. |
| `review_status` | Extracted, needs review, cross-checked, human verified, rejected or superseded. |

Personal names, phones and emails from the RSWC directory are not part of the default research output.

## Capacity observation

| Field | Meaning and rule |
|---|---|
| `facility_reference` | Reviewed link to a facility record, not a name-only join. |
| `capacity_measure` | Storage capacity, usable capacity, chamber count, cooling capacity or another source-defined measure. |
| `original_numeric_value` / `normalized_numeric_value` | Raw value and separately reviewed numeric representation. Missing, not reported and zero remain distinct. |
| `original_unit` / `normalized_unit` | Unit pair; no conversion without documented equivalence. Metric tonnes, quintals, cubic metres, kW and throughput are not interchangeable. |
| `capacity_status` | Installed, sanctioned, available, occupied or source-specific status. |
| `reference_date_or_period` | Date/period to which the capacity applies. |
| `source_provenance` | Publisher, title, URL/file identity, fingerprint and locator. |
| `review_status` | Evidence lifecycle state. |

## District infrastructure statistic

Use for NHB-like aggregates when no facility rows are available: original district label, category, reference period, measure, raw/normalized value, unit, geographic aggregation level, source locator and review status. A state statistic must not be represented as a sum of unobserved district facilities.

## Infrastructure development project

Use only for MoFPI/AIF-like records: project identifier when supplied, project name, project district/location, facility components, project cost, sanctioned/revised grant, physical progress, project reference date, source provenance and review status. `Completed` in a project-status field is not automatically `operational` in a facility table.
