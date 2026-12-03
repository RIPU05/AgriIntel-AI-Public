# AgriIntel frontend foundation

Next.js App Router shell for the approved E3 direction. This milestone establishes routes, brand assets, shared components and a read-only typed API boundary; live record exploration is a later milestone.

```powershell
npm.cmd ci --ignore-scripts
npm.cmd run dev -- --hostname 127.0.0.1
```

The local preview is `http://127.0.0.1:3000/`. Copy `.env.example` to `.env.local` only if the local FastAPI server uses a different address. The browser-facing pages do not call the API yet; the server-side client is in `src/lib/api.ts`.

Public routes: `/`, `/methodology`, `/research-scope`, `/about`. Workspace routes: `/workspace/explore`, `/workspace/sources`, `/workspace/review`, `/workspace/reports`. The latter three honestly state capability boundaries; no approval, PDF preview or workspace export is enabled.

Methodology, Research Scope and About are complete public information pages. The scope table is an explicitly dated 3 December 2026 read-only local sample, not a live metric; refresh its source and status counts before reusing it as a later-period statement.

`public/brand/` contains the approved-direction SVG reconstruction. The three locally packaged fonts are licensed under SIL OFL 1.1; redistribution notices are in `public/font-licenses/`. The approved raster references remain design references, not research imagery.

The public homepage is implemented in `src/app/(site)/page.tsx` with its page-specific styles in `src/app/(site)/homepage.css`. The owner-supplied desktop/mobile hero WebP files are AI-generated illustrative imagery, disclosed on the page; their status and use are documented in `public/images/IMAGE-PROVENANCE.md` and `public/images/ASSET-REQUIREMENTS.md`. The evidence transformation is HTML/CSS with explicitly illustrative text; it is not a PDF or source-document preview.
