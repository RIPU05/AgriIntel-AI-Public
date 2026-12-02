# Data schema

> The four SQLite tables below are implemented for historical FPO research. The broader entities listed later remain proposed.

## Implemented SQLite tables

- `sources`: ID, title, publisher, original URL, nullable publication date, retrieval date, registered PDF SHA-256 and reference-period notes.
- `fpo_records`: ID and source FK; state, district, raw/normalized name and registration date, page/row/excerpt, complete raw row JSON, review status, duplicate flag, review notes and timestamps. A unique `(source_id, claim_sha256)` distinguishes exact claims; differing rows at one locator remain separate.
- `import_runs`: ID, source FK, input SHA-256, timestamp, input/inserted/skipped counts, nullable error information. Unique `(source_id, input_sha256)` makes byte-identical imports idempotent. Rejected imports are not persisted because the import transaction rolls back.
- `verification_events`: ID, record FK, reviewer, decision, reason, prior/new status and timestamp. No API writes events or promotes records to human-verified yet. A database constraint prevents unreviewed `human_verified` rows.

SQLite foreign keys are enabled. Raw empty strings are retained separately from normalized null dates. The source PDF itself and review file remain local ignored files, not database blobs.

Milestone 3 implements only an in-memory FPO import record and XLSX export, not the database tables proposed below. It retains source URL, publisher, title, unknown publication date, retrieval date, PDF hash, local input hash, page/row locator, complete raw input fields, normalized district/name/registration date, status, duplicate flag, review notes, and explicit verification events. The source PDF's list-as-of period is unknown; a row's registration date is an event date.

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
