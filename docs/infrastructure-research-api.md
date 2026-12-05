# Infrastructure research API

The read-only routes are registered in [infrastructure_api.py](../backend/agriintel/infrastructure_api.py) and query SQLite tables; they do not use hardcoded statistics or serve source PDFs.

Implemented routes:

- `GET /api/v1/infrastructure/readiness`
- `GET /api/v1/infrastructure/warehouses`, `/{id}`, `/{id}/evidence`
- `GET /api/v1/infrastructure/cold-storage`, `/{id}`, `/{id}/evidence`
- `GET /api/v1/infrastructure/projects`, `/{id}`, `/{id}/evidence`
- `GET /api/v1/infrastructure/districts`
- `GET /api/v1/infrastructure/categories`
- `GET /api/v1/infrastructure/statistics`

All list routes use stable ID ordering and bounded `limit`/`offset` pagination. Supported filters are limited to fields in the candidate contracts: district/location/category/source/reference/review status for warehouses; state/district/category/measure/reference period/unit/geographic level/source/review status for cold-storage observations; and district/category/project status/reference date/source/review status for projects.

Readiness reports `infrastructure_schema_not_installed`, `empty` or `synthetic_test_dataset`. It does not automatically migrate or substitute fictional data for the genuine unavailable database. Responses include source title, publisher, official URL, fingerprint, original/normalized values, units, periods and locators, while excluding personal contact fields and private server paths.
