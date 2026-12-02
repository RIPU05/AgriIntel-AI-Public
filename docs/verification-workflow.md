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
- `GET /api/v1/records/{id}/evidence`: original source identity, hash and retrieval date, locator, raw row, normalized fields and notes.
- `GET /api/v1/records/{id}/history`: complete event history in event-ID order.
- `POST /api/v1/records/{id}/review`: JSON action, reviewer, reason, evidence_checked and optional corrections.

For a pre-review SQLite database, run `python -m agriintel.review_migration` with the same `AGRIINTEL_DATABASE_URL` used by the server. The command creates an ignored timestamped backup and is idempotent. Back up and test a copy before upgrading valuable local data. Until upgraded, reads work but review writes return 503. No arbitrary file path is accepted by the HTTP review endpoints.
