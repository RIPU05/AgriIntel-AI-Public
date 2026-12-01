# AGENTS.md

## Project purpose and stack

AgriIntel AI is an evidence-first agricultural research platform for district-level intelligence in India. The planned stack is Python/FastAPI, SQLAlchemy, Pydantic, SQLite initially, Next.js/TypeScript, pytest, and CSV/XLSX export.

## Repository structure

- docs/: requirements, architecture, methodology, schema, decisions, source audit, and development history.
- evidence/: authentic lifecycle evidence and tracking; private captures are ignored.
- backend/: planned FastAPI application.
- frontend/: planned Next.js application.
- data/: planned local application data; local data is ignored.
- imports/, exports/, private-research/: local or restricted material; do not commit.

Only directories that contain committed files currently exist.

## Evidence-first research rules

1. Do not invent FPO names, capacities, production, prices, locations, or statistics.
2. Preserve original URL or file identity, publisher, publication date when available, retrieval date, and page/table/row/excerpt evidence.
3. Keep raw extracted values and normalized values distinguishable.
4. Distinguish discovered, extracted, normalized, cross-checked, human-verified, rejected, and needs-review states.
5. An LLM assertion is never verification by itself.
6. Missing, not reported, and zero are different states.
7. Preserve conflicting claims; do not silently overwrite them.
8. Label all demo or synthetic UI data clearly. Do not create synthetic agricultural research records.

## Source and scraping rules

Use permitted public datasets, official downloads, APIs, or user-uploaded files. Do not bypass CAPTCHAs, access controls, robots restrictions, or website terms. Do not perform bulk scraping without explicit approval and a documented lawful access method. Search results and LLM output are leads, not evidence.

## Test-before-fix policy

When a defect is reported, reproduce it with a focused test or documented failing case before changing implementation. Add or update a regression test, make the smallest focused change, then run the relevant tests and review the diff.

## Safe Git practices

- Use small, focused commits with meaningful messages.
- Review git status and git diff before staging.
- Stage only files in scope.
- Never use destructive reset or checkout commands without explicit approval.
- Do not push, publish, or create a pull request without approval.
- Do not commit private documents, local databases, exports, credentials, or unapproved research material.

## Secret management

Keep credentials and tokens in local environment variables or an approved secret manager. Commit only .env.example with placeholder names and no secrets. Never log secrets or place them in source, tests, screenshots, or evidence.

## Verification and test requirements

Before considering a feature complete:

- Validate provenance and source references.
- Test missing values and unit/date handling.
- Test conflicting claims and invalid verification transitions.
- Run focused tests, then the broader suite where available.
- Review the final diff and confirm no private data is included.

## Development evidence

Record authentic Codex lifecycle evidence in evidence/lifecycle-tracker.md and docs/development-log.md. Record model and reasoning settings only when observable in the Codex interface or command output. Never fabricate screenshots, tool calls, results, history, or model settings.
