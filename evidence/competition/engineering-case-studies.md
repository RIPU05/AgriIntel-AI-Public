# Six evidence-backed engineering cases

These are bounded defect and design cases, not claims of scientific validation or user adoption. Each surviving reference below was checked with `git show <hash>`. Original case-specific commits that are no longer verifiable remain identified as unavailable; related references support only the files/diffs they actually contain.

## 1. SQLite decimal precision

- **Commit traceability:** original case-specific commit unavailable after sanitization. Related surviving evidence: `309d9bc` changes crop API aggregation and tests; `9c2b541` further updates crop API tests. These are related regression evidence, not replacement IDs for the original fix.

- **Original problem/failure:** a synthetic crop value `123456789012345.6789` returned as `123456789012345.6719` after SQLite/SQLAlchemy `Numeric` round-trip. [Crop API regression](../../tests/test_crop_api.py) recorded the failing case before correction.
- **Investigation/decision:** Codex traced the display and sum to a float-coerced compatibility field. Preserve the original numeric text as exact Decimal authority; withhold totals when exact values cannot be recovered.
- **Outcome/limit:** focused test and full suite passed; [API](../../backend/agriintel/api.py) now returns the exact text-derived value. Other source formats still require their own validation.

## 2. Conflicting and incomparable claims

- **Commit traceability:** original case-specific commits unavailable after sanitization. Related surviving evidence: `309d9bc` changes crop aggregation safeguards/tests; `9c2b541` changes crop and market API tests. Neither is represented as the missing original commit.

- **Original problem/failure:** crop totals could combine different periods or two claims from one source cell; market comparisons could mix independent sources. [Crop](../../tests/test_crop_api.py) and [market](../../tests/test_market_api.py) tests reproduce these unsafe cases.
- **Investigation/decision:** compare source, period, measure, unit and logical locator before any sum; keep conflicting claims as separate rows and return a limitation instead of a number.
- **Outcome/limit:** incompatible totals are withheld, and source-matched market comparisons pass. A human must still adjudicate which conflicting claim is correct.

## 3. Provenance and uncertainty

- **Commit traceability:** original extraction-case commits unavailable after sanitization. Related surviving evidence: `0dfbda4` adds the methodology/source-evidence rules; `2dcfbe7` adds source models and API tests; `309d9bc` adds crop evidence fields and extraction/API tests.

- **Original problem:** official documents mix periods, districts, units, missing markers and personal/contact fields; public access does not grant reuse. The [source audit](../../docs/source-acquisition-audit.md) and [rights register](../../docs/source-rights-register.md) record access and permission limits.
- **Investigation/decision:** source-specific extraction retained raw/normalized values and page/row/column locators; [crop](../../tests/test_crop_extract.py), [market](../../tests/test_market_arrival_extract.py) and [infrastructure](../../tests/test_infrastructure_extraction.py) tests check shape, markers and provenance. Genuine infrastructure extraction remained unauthorized.
- **Outcome/limit:** prepared crop/market candidates and fictional infrastructure fixtures are traceable; none is human verification or a public genuine dataset.

## 4. Reviewer identity spoofing

- **Commit traceability:** original case-specific commit unavailable after sanitization. Related surviving evidence: `9c2b541` changes operator-auth tests and backend authentication behavior. It supports the present regression evidence, not a replacement for the unavailable original.

- **Original problem/failure:** review accepted a client-supplied reviewer name. [Security regression](../../tests/test_operator_auth.py) submits a spoofed name on a fictional test copy.
- **Investigation/decision:** backend operator session supplies the reviewer identity; direct APIs require auth/CSRF and retain independent write/test-copy gates.
- **Outcome/limit:** the event records the authenticated fictional operator instead of spoofed text. Historical self-reported rows remain unchanged; session/throttle storage is still single-process.

## 5. Genuine database write protection

- **Commit traceability:** original case-specific commit unavailable after sanitization. Related surviving evidence: `9c2b541` adds `tests/test_database_read_only.py` and changes the read-only startup path; it does not stand in for the missing original commit.

- **Original problem/failure:** ordinary startup previously initialized SQLite tables/triggers; an ignored preview helper was needed to avoid genuine DDL. [Read-only startup tests](../../tests/test_database_read_only.py) cover no file creation, `PRAGMA query_only=ON` and rejected writes.
- **Investigation/decision:** default to an existing-file read-only SQLite URI and skip startup DDL; require explicit isolated-test opt-out for writes.
- **Outcome/limit:** the local genuine database hash/counts stayed unchanged, with no crop/market/infrastructure tables. This is a local protection, not a substitute for production filesystem permissions and security review.

## 6. Reproducible fictional release

- **Commit traceability:** original preparation commit unavailable after sanitization. Related surviving evidence: `0e379a3` adds the current fixture generator and verifier tests; it is cited for those surviving artifacts only.

- **Original problem:** ignored developer fixtures and restricted PDFs could not be submission dependencies. The [demo script](../../scripts/create_synthetic_demo.py) reuses committed fixture generation and refuses an existing target.
- **Investigation/decision:** Codex validated all six family counts and fictional source URLs/publishers in [demo tests](../../tests/test_competition_demo.py), then installed dependencies in a clean local clone without genuine/private files.
- **Outcome/limit:** 268 fictional records, authenticated deterministic research and evidence navigation worked; original suite 119 and clean-copy suite 118 passed. Byte-identical SQLite files are not claimed because generated timestamps vary; public hosting and genuine-data release remain blocked.
