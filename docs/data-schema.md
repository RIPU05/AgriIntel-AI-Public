# Planned data schema

> This is a proposed schema. It does not describe implemented tables.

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
