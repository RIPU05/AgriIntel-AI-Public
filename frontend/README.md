# AgriIntel frontend

Next.js App Router site and protected local research workspace. The public website remains open; `/workspace` requires the backend operator session. Read-only data uses server-rendered authenticated requests through `src/lib/api.ts`. Review decisions use a guarded same-origin server action and a fixed-path API POST; no arbitrary URL proxy or database configuration is exposed to the browser.

```powershell
& .\.venv\Scripts\python.exe -m uvicorn agriintel.api:app --app-dir backend --host 127.0.0.1 --port 8000 --no-access-log
```

Run the backend command from the repository root with the intended local `AGRIINTEL_DATABASE_URL` configuration. In another terminal:

```powershell
cd frontend
npm.cmd ci --ignore-scripts
npm.cmd run dev -- --hostname 127.0.0.1
```

The local preview is `http://127.0.0.1:3000/`; FastAPI runs on `http://127.0.0.1:8000/`. Copy `.env.example` to `.env.local` only if the loopback API uses a different address. Configure the backend operator ID and Argon2id password hash privately before signing in at `/login`; there is no default operator. Do not put secrets or database paths in `NEXT_PUBLIC_` variables. See [minimal operator security](../docs/authentication-authorization.md).

Public routes: `/`, `/methodology`, `/research-scope`, `/about`, `/login`. Workspace routes: `/workspace/ask`, `/workspace/explore`, `/workspace/explore/fpos/[recordId]`, `/workspace/crops`, `/workspace/crops/observations/[id]`, `/workspace/markets`, `/workspace/markets/arrivals/[id]`, `/workspace/infrastructure`, `/workspace/infrastructure/[type]/[id]`, `/workspace/sources`, `/workspace/review`, `/workspace/reports`. These routes require operator authentication; existing backend source and write restrictions remain independent. Crop, Market and Infrastructure Intelligence fail closed when the corresponding genuine schema is unavailable; they never substitute synthetic data in ordinary mode. The normal genuine-database preview remains read-only. There is no PDF preview.

The review page reads `GET /api/v1/review/readiness` and fails closed if the API is unavailable, the schema needs migration or local review is not enabled. Deliberate two-step review controls appear **only for an explicitly enabled isolated migrated test copy**, never for the genuine database. New decisions record the authenticated operator identity server-side; historical self-reported names are preserved. Test-copy decisions are not genuine research verification. Status, selected record and queue filters stay in the URL. The mutation boundary checks origin, session, CSRF, current status/timestamp and backend-permitted action, then relies on the backend for final validation and atomic history. See [verification workflow](../docs/verification-workflow.md) for copy/migration prerequisites and genuine-review blockers.

Explore searches the **normalized FPO name** only, with district and review-status filters. URL parameters retain filter and selected-record context. The records API returns a paginated array without a total-count field, so the UI shows only the page count and uses one-record lookahead for Next/Previous links. The Sources page combines the registered-source catalogue, persisted-source API and actual import-run API; no source-filtered record total exists.

Ingestion defaults to disabled. The Sources page exposes a two-step upload only when `GET /api/v1/ingestion/readiness` confirms a compatible schema, supported registered source, explicit local mode, loopback client and explicitly flagged isolated ingestion test copy. Upload a locally held fingerprint-matched PDF with a separately reviewed CSV/XLSX; there is no URL fetch, automatic web scraping, district parameter, PDF preview or dry run. The fixed-path server action validates origin, files and retrieval date, while the backend checks the fingerprint and commits a run transactionally. The normal genuine-database preview remains read-only. See [ingestion workflow](../docs/ingestion-workflow.md).

Reports shows real filtered historical row statistics. CSV and seven-sheet XLSX downloads work only on an explicitly enabled isolated report copy, after scope confirmation; genuine export is disabled while source redistribution rights remain unresolved. The fixed same-origin download route does not accept arbitrary backend URLs or paths. See [reporting workflow](../docs/reporting-workflow.md) for workbook structure, formula-injection handling, limits and restrictions.

The evidence inspector includes an on-demand AI evidence-analysis panel. It is disabled for genuine research records. Only an explicitly marked synthetic database with a `synthetic_ai_` source can use the deterministic test provider; its output is labelled test output, not a live model result. The OpenAI Responses adapter exists but cannot make a paid call without separate external-processing and paid-call flags. See [AI architecture](../docs/ai-intelligence-architecture.md) and [evaluation methodology](../docs/ai-evaluation-methodology.md). Never put `OPENAI_API_KEY` in a `NEXT_PUBLIC_` variable.

Ask AgriIntel is a bounded research workspace. It runs predefined, read-only queries against the local evidence table, supports district and FPO-name scope, returns record/source locators, and visibly labels the response **Offline deterministic**. It is not a general chatbot, does not accept arbitrary SQL, does not call a model, and does not change records.

Crop Intelligence is a read-only production research workspace. It supports only the filters exposed by the crop API, keeps raw/normalized values and source locators visible, separates individual crops from the source `TOTAL` category and shows compatible district comparisons only when period, season, measure and unit agree. The genuine local database currently reports crop schema unavailable. Synthetic browser testing requires a separate explicitly configured SQLite file and is persistently disclosed in the interface.

Market Intelligence is a read-only `/workspace/markets` evidence browser for annual district-level market arrivals. It uses the typed `/api/v1/markets` endpoints, keeps filter and selection state in the URL, presents a compact mobile record list, and opens full provenance at `/workspace/markets/arrivals/[id]`. Genuine schema-unavailable readiness renders an honest unavailable state; only the separately configured ignored synthetic database can populate the demonstration, which is labelled in the page. See [market workspace architecture](../docs/market-workspace-architecture.md) and [market research API](../docs/market-research-api.md).

Infrastructure Intelligence is the final standalone research workspace at `/workspace/infrastructure`. It keeps warehouse directory evidence, historical cold-storage statistics and infrastructure development projects separate, uses only the existing `/api/v1/infrastructure` read-only endpoints, preserves exact strings and evidence provenance, and excludes personal contact fields. The ignored synthetic demonstration database contains 4 warehouse records, 6 cold-storage observations and 3 project records; genuine readiness remains unavailable. See [infrastructure workspace architecture](../docs/infrastructure-workspace-architecture.md) and [infrastructure research API](../docs/infrastructure-research-api.md).

Sources also links to `/workspace/sources/prepare`, a loopback-only document preparation workbench. It previews registered-source PDF/CSV/XLSX candidates in temporary storage, shows raw and normalized values, field-level quality warnings, locators and reconciliation leads, and clearly labels every result **Not persisted**. It does not expose public uploads, generic PDF/OCR support, automatic imports, merges or model execution. See [document extraction](../docs/document-extraction-workflow.md) and [reconciliation methodology](../docs/record-reconciliation-methodology.md).

Methodology, Research Scope and About are complete public information pages. The scope table is an explicitly dated 3 December 2026 read-only local sample, not a live metric; refresh its source and status counts before reusing it as a later-period statement.

`public/brand/` contains the approved-direction SVG reconstruction. The three locally packaged fonts are licensed under SIL OFL 1.1; redistribution notices are in `public/font-licenses/`. The approved raster references remain design references, not research imagery.

The public homepage is implemented in `src/app/(site)/page.tsx` with its page-specific styles in `src/app/(site)/homepage.css`. The owner-supplied desktop/mobile hero WebP files are AI-generated illustrative imagery, disclosed on the page; their status and use are documented in `public/images/IMAGE-PROVENANCE.md` and `public/images/ASSET-REQUIREMENTS.md`. The evidence transformation is HTML/CSS with explicitly illustrative text; it is not a PDF or source-document preview.
