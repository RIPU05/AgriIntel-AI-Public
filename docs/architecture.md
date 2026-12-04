# Architecture

> Status: local API, persistence and evidence-based review implemented; dashboard, authentication, broader domain entities and PostgreSQL remain planned.

## Implemented boundaries

- `agriintel.api`: versioned HTTP routes and bounded multipart uploads; no arbitrary server paths.
- `agriintel.database` and `agriintel.models`: SQLite configuration and relational tables.
- `agriintel.schemas`: Pydantic API representations.
- `agriintel.repository`: source verification, atomic import and deterministic queries.
- `agriintel.imports`, `pdf_extract`, and existing CLIs: unchanged extraction, review and XLSX workflow.
- `agriintel.db_cli`: local reviewed-file-to-database command.
- `agriintel.review`: centralized review state machine, evidence checks and atomic decisions.
- `agriintel.review_migration`: explicit, backed-up upgrade for the existing SQLite schema.
- `agriintel.crop_migration` and `crop_persistence`: explicit crop-schema installation and two-gate, idempotent persistence; neither runs automatically.

The registered PDF SHA-256 is checked before parsing. A single transaction persists source, exact new claims and import run; failures roll back. Exact same input hash returns its existing run. Changed files preserve differing raw claims at the same locator and flag deterministic candidates. Review decisions and normalized corrections are atomic with immutable raw source fields and append-only events. All APIs are local development surfaces, with no authentication or production deployment hardening.

~~~mermaid
flowchart LR
    U[Researcher] --> N[Next.js dashboard]
    N --> A[FastAPI backend]
    A --> I[Ingestion modules]
    I --> X[Extraction modules]
    X --> Z[Normalization]
    Z --> P[Provenance and evidence tracking]
    P --> H[Human verification workflow]
    H --> D[(SQLite database)]
    D --> Q[Search and review API]
    Q --> N
    D --> E[CSV / XLSX export]
~~~

## Planned boundaries

- Next.js dashboard: source management, search, evidence review, and export controls.
- FastAPI backend: validation and domain/review APIs implemented; export orchestration planned.
- Ingestion/extraction: permitted uploads, official downloads, and narrowly scoped adapters; no unauthorized scraping.
- Normalization: district, entity, crop, commodity, unit, and date normalization while preserving raw values.
- Provenance: source metadata, evidence locations, retrieval dates, and audit events.
- Human verification: explicit reviewer decisions implemented locally; authenticated identity planned.
- SQLite: initial local persistence; PostgreSQL remains a later migration option.

The diagram remains a target-state view: Next.js, generalized normalization and UI-linked export are not yet implemented.
