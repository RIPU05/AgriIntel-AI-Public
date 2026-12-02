# Feature prioritization — credible FPO launch slice

**Rule:** prioritize a complete source → claim → review → export loop over a broad set of empty domain pages. “Implemented” below means backend/CLI capability, not a finished workspace UI. This is a design proposal, not a release commitment.

| Feature | Class | Current reality and proposed role |
| --- | --- | --- |
| Research overview | Supporting | Backend statistics exist. Proposed task-oriented landing view: pending work and recent sources, not decorative KPIs. |
| District intelligence | Supporting | District filtering exists for FPO records. Cross-domain district profiles are not implemented; do not market them yet. |
| FPO directory | Core | Historical FPO records and search/filter API exist. A usable record-list UI is proposed. |
| Source catalogue | Core | Source table/list/detail exist. Show publisher, URL, retrieval date, hash and scope before import/use. |
| Data ingestion | Core | Registered-source CSV/XLSX + matching PDF import exists. Proposed guided UI must explain the hash gate and errors. |
| Evidence inspection | Core | Evidence endpoint exists. Proposed comparison view must separate raw and normalized fields. |
| Verification queue | Core | Queue and decisions exist, but genuine local DB needs explicit migration and reviewers are unauthenticated. Gate real approvals until identity/upgrade are addressed. |
| Review history | Supporting | Event history exists; display within record evidence, not as a disconnected top-level module. |
| Data-quality reporting | Supporting | Review notes/statuses and export summary exist. Start with actionable exceptions, not a separate analytics suite. |
| AI research agent | Future scope | No agent implemented. Source-backed suggestions only after workflow and trust research. |
| Crop statistics | Future scope | No persisted crop records or validated district coverage. |
| Agricultural infrastructure | Future scope | No persisted facility dataset or verified coverage. |
| Market intelligence | Future scope | No persistent market/price dataset; avoid implying live prices. |
| Export tools | Core | XLSX export CLI exists. Workspace export is proposed and needs a provenance-preserving endpoint/UI design. |
| Automation | Future scope | No background jobs or scheduled research. Needs source permissions and failure review first. |

## If only 40% survives

Six of the 15 listed capabilities survive as **the launch task loop**: FPO directory, source catalogue, data ingestion, evidence inspection, verification queue, and export tools. They collectively let a researcher acquire permitted evidence, find a claim, assess it, record a decision and carry a traceable result onward. Supporting capabilities should appear as embedded context where already available: district filters inside the directory, history inside evidence, and quality counts inside the queue. No separate navigation item is required for each.

**Launch gate:** because the real local database has not been upgraded and reviewer identities are self-reported, verification actions should remain a controlled local research workflow until explicit migration and authentication decisions are made. A proposed UI must not present those controls as a production-ready public feature.

## Feature-bloat warning signs

- A homepage filled with crop, mandi and facility cards despite no source-backed data for those domains.
- A generic “AI insights” chat that cannot expose source, uncertainty and human decision boundaries.
- Separate overview, dashboard, quality, history and analytics destinations that repeat the same counts.
- Broad automation before import permissions, exception handling and review ownership are defined.
- Exporting polished-looking findings without status, reference period and provenance fields.

**Sequencing hypothesis:** first test the six-feature loop with real target users; then prioritize missing capabilities from observed failure points, not a speculative feature checklist.
