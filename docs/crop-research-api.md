# Crop research API (Milestone 12C.2B)

All crop routes are read-only. They never create tables, expose server paths, serve the private PDF, or perform external processing.

## Readiness

`GET /api/v1/crops/readiness` returns `crop_schema_not_installed`, `empty`, `synthetic_test_dataset`, `restricted_dataset_access`, `authorized_genuine_dataset`, `incompatible_schema`, or `database_unavailable`. The genuine legacy database currently returns `crop_schema_not_installed`. No unavailable state returns fabricated observations.

## Endpoints and filters

| Endpoint | Behavior |
|---|---|
| `GET /api/v1/crops/observations` | Bounded, stable-ID-sorted observations. Supports `district`, `crop`, `category`, `reference_period`, `season`, `statistical_measure`, `unit`, `source_id`, `geography`, `category_level`, `review_status`, `limit`, and `offset`. |
| `GET /api/v1/crops/observations/{id}` | One observation or 404. |
| `GET /api/v1/crops/observations/{id}/evidence` | Same typed observation with complete provenance; it does not return the source file. |
| `GET /api/v1/crops/districts` | Distinct district-level normalized labels. |
| `GET /api/v1/crops/categories` | Distinct source crop/category labels. `total` is the combined source category. |
| `GET /api/v1/crops/statistics` | Deterministic district-row total for one crop/category and compatible filters. A crop/category is required. |
| `GET /api/v1/crops/published-totals` | Published `state_total` rows only. |

Ordinary observations default to `geography=district`; state totals require `geography=state_total` or explicit `all`. `category_level=individual` excludes `total`; `category_level=combined` selects only `total`. Invalid mixed filters return 422.

## Evidence and aggregation safeguards

Observation responses include source identity, publisher, official URL, SHA-256, original and normalized district/crop labels, raw numeric text, Decimal normalized value, units, reference period, physical/printed pages, table/row/column locators, quality warnings and review status. Private paths and PDF bytes are never returned.

The source columns are five individual crops—Rice, Jowar, Bajra, Maize and Small Millets—and one combined `TOTAL` category. The API never sums state totals with district rows, individual crops with `TOTAL`, or incompatible periods, seasons, measures, units or geographic levels. Yield calculations are not implemented because compatible area observations are absent.

SQLite `NUMERIC(20,4)` storage and Pydantic Decimal responses preserve supported decimal values without floating-point conversion. Original numeric text remains separately stored, including literal zero and unresolved markers.

## Safe migration and synthetic procedure

```powershell
.\.venv\Scripts\python.exe -m agriintel.crop_migration --database C:\path\to\approved-copy.sqlite3
```

The migration requires an existing explicit target and creates a timestamped backup before schema creation. Synthetic API tests use a temporary SQLite file, fictional rows only, and never import the 204 genuine extracted values.

Source redistribution rights for the Rajasthan publication remain unresolved. No public crop export, original-document endpoint, external AI processing, or genuine database migration is enabled.
