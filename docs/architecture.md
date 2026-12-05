# Research architecture

> Status: four standalone research domains and minimal local operator authentication are implemented. Product feature scope is frozen. Genuine data activation, source-rights decisions and deployment remain blocked.

## Implemented boundaries

- The Next.js workspace provides FPO, Crop, Market and Infrastructure Intelligence as separate views. Warehouse directory, historical cold-storage statistics and infrastructure projects remain separate observation families within Infrastructure.
- FastAPI exposes bounded read-only research APIs, readiness states and provenance-bearing details for each domain. The shared `sources` table retains publisher, title, original URL, retrieval and publication dates when available, reference-period notes and fingerprint. Source registration or extraction is not persistence or verification.
- Ask AgriIntel uses fixed deterministic SQLAlchemy query shapes against installed local tables. It routes citations to each domain's existing evidence detail page. It never calls a model, writes a record, generates SQL from the question, or merges statistical measures.
- Review states distinguish extracted, needs-review, human-verified and rejected claims. An extracted row is not a verified organization or facility.
- Existing reports and CSV/XLSX export remain **FPO-only** and retain their established rights and genuine-data restrictions. No cross-domain report or new format was added.
- FastAPI denies `/api/v1/` research and operational access without an operator session by default. Next.js redirects unauthenticated workspace navigation; backend authorization, CSRF and existing operational gates remain authoritative. See [minimal operator security](./authentication-authorization.md).
- Crop, market and infrastructure schema installation requires explicit guarded migrations and never runs at ordinary startup. The genuine database currently has 15 FPO records and none of those three schemas.

~~~mermaid
flowchart LR
    UI[Existing workspaces and Ask] --> API[FastAPI read-only research APIs]
    API --> FPO[(FPO rows)]
    API --> CROP[(Crop observations)]
    API --> MARKET[(Market arrivals)]
    API --> INFRA[(Infrastructure observations)]
    FPO & CROP & MARKET & INFRA --> SOURCE[(Shared source registry)]
    FPO --> REPORT[Existing FPO-only reports]
~~~

## Evidence and availability

The deterministic query layer checks whether each domain schema exists and contains rows before querying it. A missing or empty dataset is disclosed, not searched or replaced by synthetic data. Responses retain source IDs and page/row locators; the existing detail routes expose fuller provenance. Synthetic-only databases receive a visible disclosure in Ask. Numeric observations are presented as original strings, not combined into new cross-domain totals. Units, periods, district boundaries and independent claims remain distinct. Current operation, shortages, surplus, ratios and investment conclusions are unsupported.

## Stabilization status — not new feature scope

- Milestone 14 closed the confirmed local crop/market exact-decimal API defect, incompatible market text-schema behavior, incompatible and conflicting claim totals, and newly generated synthetic source metadata. The [release-readiness audit](./release-readiness.md) records exact tests and remaining limits.
- Resolve integrated-browser screenshot reliability, CSS preload/prefetch warnings and final populated-mobile visual approval. Populated crop and market Next/Previous pagination were exercised in Milestone 14.
- Resolve source reuse/redistribution and external-processing rights, the later MoFPI brief's intended artifact identity and authorization for genuine crop, market and infrastructure dataset activation. The ignored local MoFPI file matched its original acquisition hash on recheck.
- Complete any deferred live AI evaluation only under separate explicit authorization; no external AI request is part of this integration.

The [research methodology](./research-methodology.md), [source rights register](./source-rights-register.md), [AI architecture](./ai-intelligence-architecture.md) and domain-specific architecture documents remain the detailed authorities for those boundaries.
