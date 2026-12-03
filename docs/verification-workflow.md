# Evidence-based verification workflow

This is a local-only, unauthenticated research workflow. Reviewer names are self-reported. No LLM decision is an approval, and no historical sample row has been approved by this milestone.

## Decisions and transitions

The single implementation map is `TRANSITIONS` in `backend/agriintel/review.py`.

| Action | Allowed prior status | New status | Additional rule |
| --- | --- | --- | --- |
| `request_review` | extracted, human_verified | needs_review | Prior approval is invalidated if present. |
| `correct` | extracted, needs_review, human_verified, rejected | needs_review | At least one normalized name, date or district field must be supplied; raw fields stay unchanged. |
| `approve` | extracted, needs_review | human_verified | Explicit evidence check, complete provenance, resolved required fields, no unresolved duplicate flag. |
| `reject` | extracted, needs_review, human_verified | rejected | Reason required; evidence remains available. |
| `resolve_duplicate` | needs_review | needs_review | Evidence check and reason required; reviewer attests the candidate was resolved. Other claims remain independent. |

Reviewer and reason are always required; evidence_checked is explicitly supplied for every event. The review service commits the event and status/value change together. Every event records prior status, new status, previous normalized values and corrected normalized values when applicable. The latest approval event is required by a SQLite trigger before a status can become `human_verified`. Correcting a verified claim or importing a conflicting candidate returns it to `needs_review`; a fresh approval is required.

Possible duplicates/conflicts are identified deterministically by matching source and page/row, or source plus case-insensitive district and normalized name, when raw claims differ. Both claims are kept; both are flagged with review notes. This is a candidate signal, not an entity merge or proof that either claim is wrong. Resolving one candidate does not resolve the other.

## API and upgrade

- `GET /api/v1/review/queue`: extracted/needs_review records, optional district and status filters, limit/offset, stable ID ordering, reason and duplicate flag.
- `GET /api/v1/review/readiness`: schema compatibility, write availability, missing prerequisites, data context, self-reported identity warning and the backend transition map. A read-only GET is never treated as proof that writes are ready.
- `GET /api/v1/records/{id}/evidence`: original source identity, hash and retrieval date, locator, raw row, normalized fields and notes.
- `GET /api/v1/records/{id}/history`: complete event history in event-ID order.
- `POST /api/v1/records/{id}/review`: JSON action, self-reported reviewer, reason (at least 10 non-space characters), evidence_checked, expected_status, expected_updated_at and optional normalized-field corrections. Unknown fields are rejected. A stale status or timestamp returns 409; SQLite obtains a write reservation before reading the current row. An event and record change commit atomically, and every accepted action advances updated_at.

Review writes default to **disabled**. In Milestone 10E, the API allows them only when the database is schema-compatible, `AGRIINTEL_REVIEW_MODE=local`, the client is on loopback, and `AGRIINTEL_REVIEW_TEST_COPY=1` names an `agriintel-review-*.sqlite3` isolated copy. The Next.js server action additionally requires a same-origin loopback request and `data_context=isolated_test_copy`; it never accepts an arbitrary backend URL. Tests may use the explicit in-process TestClient override. A missing API, legacy schema or missing prerequisite fails closed. The genuine local database remains unmigrated and read-only.

To exercise the workflow, create a copy with SQLite's backup API while opening the genuine database read-only, set `AGRIINTEL_DATABASE_URL` to that **copy**, and run `python -m agriintel.review_migration` only against it. The migration creates an ignored timestamped backup and is idempotent. Verify copied row/source/evidence values and foreign keys, then start the API bound to `127.0.0.1` with the three review environment settings above. Do not use a filesystem copy of a live WAL database. The copy, backups and research screenshots remain ignored. Never use test decisions as genuine verification.

Genuine review is a separate owner-approved milestone: authenticate and authorize reviewers, bind services to a protected local/trusted deployment context, define role and audit-retention policy, back up and approve the genuine schema migration, and only then deliberately replace the test-copy gate. A typed self-reported name is **not** an authenticated identity; review events are persisted history, not a cryptographically immutable audit log.
