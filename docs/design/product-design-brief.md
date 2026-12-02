# AgriIntel AI — product design brief

## Decision in one line

Design an evidence-first research workbench for district-level agricultural claims, starting with historical FPO listings. Make the public website explain the method and the workspace help a researcher move from source to defensible finding.

## What is known, and what is not

**Confirmed project facts (repository evidence, not user validation):** a local FastAPI/SQLite backend supports registered-source PDF validation, CSV/XLSX ingestion, 15 historical SFAC FPO records, district/name/status retrieval, evidence views, review decisions/history, and XLSX export via CLI. The 15 rows are 13 `extracted`, 2 `needs_review`, and 0 `human_verified`. The research database and original PDF are local. The review migration has not been applied to the genuine database; review writes there remain unavailable until an explicit upgrade. There is no frontend, authentication, public deployment, broad crop/market/infrastructure dataset, or live AI agent.

**Product hypotheses to validate:** researchers currently reconcile PDFs, spreadsheets, bookmarks and notes by hand; provenance loss and uncertainty are costly; a source-to-claim-to-decision workflow is more useful than a large dashboard; district is a useful first search axis; reviewers will accept a deliberate evidence gate before approval. None of these statements is an interview or market finding.

## Intended users and jobs

| User | Priority | Job to test | Boundary |
| --- | --- | --- | --- |
| Independent agricultural researcher or research analyst | Primary hypothesis | Assemble a defensible district-level FPO brief from permitted sources. | Current implementation is historical FPO-only. |
| Research reviewer or team lead | Primary hypothesis | Resolve uncertain claims and document why a value was accepted or rejected. | Identity is self-reported locally, not authenticated. |
| NGO/program analyst, journalist, or policy researcher | Secondary hypothesis | Inspect source-backed records and export a traceable subset. | Needs discovery and access research before designing for them. |
| Data steward or source curator | Secondary hypothesis | Register a source, import a reviewed file, and manage quality exceptions. | Current API only accepts registered sources with matching original PDF hashes. |

## Problem and opportunity

The core problem is not a lack of charts; it is difficulty preserving **what a source actually says**, **which record a claim came from**, **which values were normalized**, and **what a human has or has not verified** while moving between district research tasks. Possible current workarounds—spreadsheet tabs, PDF search, shared-drive folders, manual citations and ad hoc notes—are hypotheses for field research, not observed behavior. The product deserves to exist if it materially shortens the path from a found claim to a citeable, reviewable result without disguising ambiguity. Its strongest proposed value proposition is: **find district-level FPO claims and inspect the exact evidence and review status before using them.**

**Alternative workflows to investigate (not a competitive audit):** direct official-source downloads and PDF search may preserve source authority but require manual row tracking; spreadsheet/drive workflows may support flexible comparison but depend on disciplined citations and status conventions; general-purpose BI or mapping tools may help summarize data but need a reliable evidence layer first; manual notes or commissioned research may produce a brief but make later corrections harder to propagate. Ask users which of these they actually use, what each does well, and where provenance fails before claiming a product advantage.

## Product experience architecture

| Experience | Responsibility | Entry points | Explicit non-goals |
| --- | --- | --- | --- |
| **Public website** (proposed) | Explain audience, scope, example evidence trail, historical-data caveat, method, and current availability. | Search/referral → concise homepage → methodology/sample explanation → request access or repository documentation, if offered. | No unsubstantiated coverage claims, synthetic records presented as real, or live research interaction masquerading as marketing. |
| **Research workspace** (proposed UI over existing local API) | Help people find records, inspect evidence, resolve a queue, import registered sources, and export findings. | Open workspace → continue task, search by district/name, review queue, or import source. | No marketing hero, generic KPI wall, automatic approval, or unavailable crop/market modules. |

**Proposed workspace navigation by goal:** Find records · Review uncertainty · Add a source · Export findings. Source catalogue and review history are contextual destinations within these tasks. A compact home may show “continue where you left off” and quality exceptions; it is not a default dashboard of decorative totals. The public website and workspace should share terminology and evidence cues, but not the same page density.

## Design principles and visual direction

1. **Evidence before decoration.** Start record views with claim, status, period, source and locator. Use charts only when they answer a research question and have inspectable provenance.
2. **Readable density.** Use a strong typographic hierarchy, aligned columns, restrained colour, sticky field labels, and adjustable table density. Preserve full names and excerpts without forcing truncation as the only view.
3. **Time is part of the claim.** Show “historical source” and its known/unknown reference period near every record. Never imply a past FPO listing proves current operation.
4. **Uncertainty is visible language.** `extracted`, `needs review`, `human verified`, and `rejected` require distinct text labels and explanations, not colour alone. Empty, not reported and zero must render differently.
5. **Accessible by default.** Keyboard-operable filters and review controls, visible focus, sufficient contrast, text alternatives, responsive reading order, and no hover-only evidence.
6. **Stable research vocabulary.** “Source,” “claim/record,” “evidence,” “normalized value,” and “review decision” retain the same meanings across pages and exports.
7. **Transparent assistance.** Any future AI suggestion must be labelled as a lead with its source and uncertainty; it cannot adopt human-review styling or silently alter a record.
8. **Human control is explicit.** Approval requires a deliberate evidence-checked action; correction shows old and proposed normalized values and invalidates prior approval.

**Visual identity direction (hypothesis for testing):** a research atlas or field notebook, not a SaaS template—warm off-white reading surfaces, deep ink text, one restrained agricultural accent, precise grid lines, source-document typography, generous margins around dense evidence, and small locator/status marks. Avoid stock farm imagery, gradient-glow AI motifs, oversized KPI cards, and icon-first navigation. Distinction should come from purposeful evidence layout and microcopy, not ornament. Validate legibility and cultural fit with real users before locking a palette or typeface.

## Main risks and validation gates

- **Trust:** a polished interface may cause users to treat unverified historical claims as current facts. Test status and period comprehension before public use.
- **Scope:** broad crop, infrastructure and market navigation could imply data coverage that does not exist. Launch with the FPO slice; disclose missing domains.
- **Review integrity:** unauthenticated self-reported reviewer names are unsuitable for multi-user trusted verification. Do not expose approval UI against genuine data before authentication and the explicit database upgrade.
- **Workflow fit:** users may need comparison, bulk review, or export formats different from the present API/CLI. Validate with task observation before building those features.
- **Source friction:** a registered-source hash requirement is trustworthy but may be hard to understand. Test the import explanation and failure recovery.

Design approval gate: observe target users attempting search, evidence interpretation, uncertainty triage and export; revise navigation and language from those findings. No customer validation has yet been performed.
