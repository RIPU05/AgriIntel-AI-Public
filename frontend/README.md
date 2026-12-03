# AgriIntel frontend

Next.js App Router site and local read-only research workspace for historical FPO records. The workspace uses server-rendered GET requests through `src/lib/api.ts`; it does not proxy arbitrary URLs or expose local database configuration to the browser.

```powershell
& .\.venv\Scripts\python.exe -m uvicorn agriintel.api:app --app-dir backend --host 127.0.0.1 --port 8000 --no-access-log
```

Run the backend command from the repository root with the intended local `AGRIINTEL_DATABASE_URL` configuration. In another terminal:

```powershell
cd frontend
npm.cmd ci --ignore-scripts
npm.cmd run dev -- --hostname 127.0.0.1
```

The local preview is `http://127.0.0.1:3000/`; FastAPI runs on `http://127.0.0.1:8000/`. Copy `.env.example` to `.env.local` only if the loopback API uses a different address. Do not put secrets or database paths in `NEXT_PUBLIC_` variables.

Public routes: `/`, `/methodology`, `/research-scope`, `/about`. Workspace routes: `/workspace/explore`, `/workspace/explore/fpos/[recordId]`, `/workspace/sources`, `/workspace/review`, `/workspace/reports`. Explore and Sources read genuine local API data. Review and Reports continue to state capability boundaries; no approval, PDF preview or workspace export is enabled.

Explore searches the **normalized FPO name** only, with district and review-status filters. URL parameters retain filter and selected-record context. The records API returns a paginated array without a total-count field, so the UI shows only the page count and uses one-record lookahead for Next/Previous links. The sources API lists persisted sources, not all registered sources, and has no source-filtered record total.

Methodology, Research Scope and About are complete public information pages. The scope table is an explicitly dated 3 December 2026 read-only local sample, not a live metric; refresh its source and status counts before reusing it as a later-period statement.

`public/brand/` contains the approved-direction SVG reconstruction. The three locally packaged fonts are licensed under SIL OFL 1.1; redistribution notices are in `public/font-licenses/`. The approved raster references remain design references, not research imagery.

The public homepage is implemented in `src/app/(site)/page.tsx` with its page-specific styles in `src/app/(site)/homepage.css`. The owner-supplied desktop/mobile hero WebP files are AI-generated illustrative imagery, disclosed on the page; their status and use are documented in `public/images/IMAGE-PROVENANCE.md` and `public/images/ASSET-REQUIREMENTS.md`. The evidence transformation is HTML/CSS with explicitly illustrative text; it is not a PDF or source-document preview.
