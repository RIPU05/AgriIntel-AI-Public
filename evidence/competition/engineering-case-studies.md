# Six evidence-backed engineering cases

These are bounded defect and design cases, not claims of scientific validation or user adoption. Each commit can be inspected with `git show <hash>`.

## 1. SQLite decimal precision — `commit reference unavailable in sanitized history`

- **Original problem/failure:** a synthetic crop value `123456789012345.6789` returned as `123456789012345.6719` after SQLite/SQLAlchemy `Numeric` round-trip. [Crop API regression](../../tests/test_crop_api.py) recorded the failing case before correction.
- **Investigation/decision:** Codex traced the display and sum to a float-coerced compatibility field. Preserve the original numeric text as exact Decimal authority; withhold totals when exact values cannot be recovered.
- **Outcome/limit:** focused test and full suite passed; [API](../../backend/agriintel/api.py) now returns the exact text-derived value. Other source formats still require their own validation.

## 2. Conflicting and incomparable claims — `commit reference unavailable in sanitized history`, `commit reference unavailable in sanitized history`

- **Original problem/failure:** crop totals could combine different periods or two claims from one source cell; market comparisons could mix independent sources. [Crop](../../tests/test_crop_api.py) and [market](../../tests/test_market_api.py) tests reproduce these unsafe cases.
- **Investigation/decision:** compare source, period, measure, unit and logical locator before any sum; keep conflicting claims as separate rows and return a limitation instead of a number.
- **Outcome/limit:** incompatible totals are withheld, and source-matched market comparisons pass. A human must still adjudicate which conflicting claim is correct.

## 3. Provenance and uncertainty — `commit reference unavailable in sanitized history`, `commit reference unavailable in sanitized history`, `commit reference unavailable in sanitized history`

- **Original problem:** official documents mix periods, districts, units, missing markers and personal/contact fields; public access does not grant reuse. The [source audit](../../docs/source-acquisition-audit.md) and [rights register](../../docs/source-rights-register.md) record access and permission limits.
- **Investigation/decision:** source-specific extraction retained raw/normalized values and page/row/column locators; [crop](../../tests/test_crop_extract.py), [market](../../tests/test_market_arrival_extract.py) and [infrastructure](../../tests/test_infrastructure_extraction.py) tests check shape, markers and provenance. Genuine infrastructure extraction remained unauthorized.
- **Outcome/limit:** prepared crop/market candidates and fictional infrastructure fixtures are traceable; none is human verification or a public genuine dataset.

## 4. Reviewer identity spoofing — `commit reference unavailable in sanitized history`

- **Original problem/failure:** review accepted a client-supplied reviewer name. [Security regression](../../tests/test_operator_auth.py) submits a spoofed name on a fictional test copy.
- **Investigation/decision:** backend operator session supplies the reviewer identity; direct APIs require auth/CSRF and retain independent write/test-copy gates.
- **Outcome/limit:** the event records the authenticated fictional operator instead of spoofed text. Historical self-reported rows remain unchanged; session/throttle storage is still single-process.

## 5. Genuine database write protection — `commit reference unavailable in sanitized history`

- **Original problem/failure:** ordinary startup previously initialized SQLite tables/triggers; an ignored preview helper was needed to avoid genuine DDL. [Read-only startup tests](../../tests/test_database_read_only.py) cover no file creation, `PRAGMA query_only=ON` and rejected writes.
- **Investigation/decision:** default to an existing-file read-only SQLite URI and skip startup DDL; require explicit isolated-test opt-out for writes.
- **Outcome/limit:** the local genuine database hash/counts stayed unchanged, with no crop/market/infrastructure tables. This is a local protection, not a substitute for production filesystem permissions and security review.

## 6. Reproducible fictional release — `commit reference unavailable in sanitized history`

- **Original problem:** ignored developer fixtures and restricted PDFs could not be submission dependencies. The [demo script](../../scripts/create_synthetic_demo.py) reuses committed fixture generation and refuses an existing target.
- **Investigation/decision:** Codex validated all six family counts and fictional source URLs/publishers in [demo tests](../../tests/test_competition_demo.py), then installed dependencies in a clean local clone without genuine/private files.
- **Outcome/limit:** 268 fictional records, authenticated deterministic research and evidence navigation worked; original suite 119 and clean-copy suite 118 passed. Byte-identical SQLite files are not claimed because generated timestamps vary; public hosting and genuine-data release remain blocked.
