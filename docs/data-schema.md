# Data schema

> The four SQLite tables below are implemented for historical FPO research. The broader entities listed later remain proposed.

## Implemented SQLite tables

- `sources`: ID, title, publisher, original URL, nullable publication date, retrieval date, registered PDF SHA-256 and reference-period notes.
- `fpo_records`: ID and source FK; state, district, raw/normalized name and registration date, page/row/excerpt, complete raw row JSON, review status, duplicate flag, review notes and timestamps. A unique `(source_id, claim_sha256)` distinguishes exact claims; differing rows at one locator remain separate.
- `import_runs`: ID, source FK, input SHA-256, timestamp, input/inserted/skipped counts, nullable error information. Unique `(source_id, input_sha256)` makes byte-identical imports idempotent. Rejected imports are not persisted because the import transaction rolls back.
- `verification_events`: ID, record FK, reviewer, action, reason, prior/new status, previous/corrected normalized values, evidence-checked flag and timestamp. Events are append-only through the review service.
- `crop_statistics`: source-backed crop cell claims with raw/parsed values, units, reference period, season, measure, source table/page/row/column provenance, quality issues, review status and claim hash. This table is installed only by the explicit crop-schema migration; normal startup does not create it.

SQLite foreign keys are enabled. Raw empty strings are retained separately from normalized null dates. The source PDF itself and review file remain local ignored files, not database blobs.

The prior `no_unreviewed_verification` check is replaced by SQLite triggers requiring the latest evidence-checked approval event before promotion. Existing databases require the explicit `python -m agriintel.review_migration` command; it makes a timestamped SQLite backup, transactionally rebuilds only the constrained records table, adds nullable event columns, checks foreign keys and is idempotent. The API keeps legacy databases readable but returns 503 for review writes until upgraded. This milestone's real-data verification did not upgrade the original local database.

The earlier in-memory import/export workflow remains available. The source PDF's list-as-of period is unknown; a row's registration date is an event date.

## Core entities

- Source: publisher, title, URL/file identity, publication date, retrieval date, access method, restrictions.
- EvidenceReference: source, page/table/row/section, excerpt or locator, extraction notes.
- ResearchRecord: domain, claim/field, raw value, normalized value, unit, district, reference period, lifecycle status.
- FPO / Enterprise: name, legal or organisational type, location, identifiers, source-backed attributes.
- Facility: type, operator, location, capacity, capacity unit, operational status, evidence.
- CropStatistic: crop, season, area, production, yield, units, reference year.
- Mandi / CommodityPrice: market, commodity, variety/grade, date, arrivals, min/max/modal price, unit.
- VerificationEvent: action, reviewer, timestamp, reason, prior and new status.
- ImportRun: input identity, source, started/completed timestamps, outcome, errors.

## Integrity rules

- Values must not be silently coerced to zero.
- Raw and normalized values must coexist when normalization occurs.
- Every verified value must have evidence and a human verification event.
- Conflicting claims must not overwrite one another.
- Source publication date and retrieval date are separate fields.
