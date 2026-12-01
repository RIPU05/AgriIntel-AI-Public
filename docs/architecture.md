# Planned architecture

> Status: PLANNED. The components and flows below are design targets, not implemented software.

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
- FastAPI backend: validation, domain APIs, review transitions, and export orchestration.
- Ingestion/extraction: permitted uploads, official downloads, and narrowly scoped adapters; no unauthorized scraping.
- Normalization: district, entity, crop, commodity, unit, and date normalization while preserving raw values.
- Provenance: source metadata, evidence locations, retrieval dates, and audit events.
- Human verification: explicit reviewer decisions; no automatic promotion to verified.
- SQLite: initial local persistence; PostgreSQL remains a later migration option.

No module is implemented as of this milestone.
