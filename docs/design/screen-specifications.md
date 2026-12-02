# Low-fidelity screen specifications

These are textual layouts, not visual designs or implemented screens. No final palette, typeface, illustration style or component library is selected. Region order defines reading and keyboard order. The dominant region on every workspace screen should serve the research task, not a KPI card grid.

## Attention-control grammar

- **Typography hierarchy:** page purpose → result/record title → evidence/status line → field labels → metadata. Use scale and weight to communicate hierarchy, not giant decorative headings.
- **Grouping:** place claim beside its status and time context; place raw and normalized values in a paired group; group source identity with locator and excerpt; keep event history separate from current status.
- **Spacing and position:** reserve the first viewport for actionable data and its trust context. Dense tables get consistent rows and breathing room between groups; source hash and long notes may appear lower without disappearing.
- **Progressive disclosure:** list row = enough to decide what to open; inspector = full evidence; source detail = complete provenance; history = ordered event detail. Never hide the fact of uncertainty or a missing source behind disclosure.
- **Contextual actions:** filter beside results, import beside source context, review action beside evidence, export beside selected findings only when supported. No repeated generic CTA bars.

## 1. Public homepage

**Primary attention:** one-sentence purpose and genuine historical scope. **Regions, top to bottom:** compact navigation; concise headline/subhead; one source → claim → review-state example; “what exists now / planned later” boundary; method CTA; footer with project status. **Behavior:** example links to How it works or a publishable sample; no fake live search. **Data:** curated approved public content, not the private local DB. **States:** if sample publication is not cleared, replace it with an abstract method diagram labelled as such. **Mobile:** single reading column, short nav, evidence example stacked in source-to-claim order.

## 2. Research explorer

**Primary attention:** query and matching FPO rows. **Regions:** compact scope line (“Historical FPO records”); search + district/status filters; active-filter summary and returned-row count (not total database count); results table; selected evidence inspector at wide widths. **Table fields:** normalized name with raw-name difference indicator, district, review status, duplicate flag, source identity/locator and registration date with missingness label. **Behavior:** filter state lives in URL; selecting a row changes detail URL and maintains list position. **Data:** `/api/v1/records`, `/api/v1/districts`, `/api/v1/sources` to map `source_id` to a title; optional `/statistics` only for a clearly scoped overall count. **States:** loading skeletons preserve table structure; no match explains filters; 404/5xx offers retry without clearing query. If the source-list fetch fails, retain the `source_id` rather than inventing a title. **Mobile:** results become structured records, not a horizontally tiny table; one claim per item, with source/status visible before expansion; detail is full page.

## 3. Evidence inspector / record detail

**Primary attention:** whether the claim is supported by the source. **Regions:** record identity + district + historical/status line; source title/publisher and page/row locator; paired raw/normalized values; excerpt; source URL, retrieval/publication dates, reference-period note and hash; review notes/duplicate flag; ordered history; contextual review action only when allowed. **Behavior:** full-page deep link; wide-screen inspector next to results; source and history are accessible headings, not hover cards. **Data:** `/records/{id}/evidence`, `/records/{id}/history`. **States:** missing field labelled specifically; missing source content does not become a fake PDF preview; 404 returns to prior results; review action shows validation/503 migration gate. **Mobile:** full-page sections with a sticky but unobtrusive Back to results; long hashes wrap or copy, never horizontal overflow.

## 4. Source catalogue

**Primary attention:** which registered source supports the research. **Regions:** catalogue heading and support boundary; source list with title, publisher, retrieval/publication dates, reference-period note and hash prefix; import-run summary; supported-import action. **Behavior:** select source → detail; import action carries selected source ID. **Data:** `/api/v1/sources`, `/api/v1/imports`; source detail uses `/sources/{source_id}`. **States:** no registered sources = explain local registry restriction; failed fetch = retry; do not show “Add any URL.” **Mobile:** stacked source entries with visible title/publisher/date; full hash in detail, not list.

## 5. Import workspace

**Primary attention:** a valid source/file pairing before submission. **Regions:** supported-source selector and source identity; accepted input explanation; reviewed CSV/XLSX picker; matching original PDF picker; retrieval date; size/hash/required-column guidance; submit and result/error region. **Behavior:** no upload until explicit submit; show progress/processing without inventing a row preview; after success show import ID, record/inserted/skipped counts and queue link. **Data:** `/api/v1/sources` lists only persisted sources, multipart `POST /api/v1/imports`, `/api/v1/imports/{id}`. **Missing:** registered-source discovery before first import, dry-run preview, arbitrary registration, row-level error report. A complete picker requires the discovery contract; a one-source local configuration must disclose its limit. **States:** field-level 422, 400 hash/format/size with retained choices where browser permits, interrupted upload retry, byte-identical run explanation. **Mobile:** single-column form with source identity repeated near submit so the pairing remains visible.

## 6. Review queue

**Primary attention:** which claim needs investigation and why. **Regions:** local/untrusted-review notice; district/status filters; queue rows with name, district, status, review reason and duplicate flag; inspector/full detail; action area only beside complete evidence. **Behavior:** select row without losing queue; review decisions require reviewer, reason and explicit evidence_checked; approval/rejection preview and confirmation; post-action focus moves to outcome, not automatically to next record. **Data:** `/api/v1/review/queue`, `/records/{id}/evidence`, `/history`, `POST /review`. **Missing:** read-only migration-readiness and authenticated-identity contracts. **States:** empty queue distinguishes no pending work from filtered-out rows; 409 explains duplicate/evidence block; 422 points to field; 503 explains explicit migration. **Mobile:** queue as structured list, detail full page, no overlay-only approval. **Current gate:** no enabled genuine-data approval UI until readiness and identity can be established; self-reported reviewer names are not authentication.

## 7. Research reports

**Primary attention:** honest capability status and a future traceable-export task. **Regions now:** concise “Workspace reports are not available yet”; explanation of local CLI XLSX path; links back to Explore and methodology. **Future regions, only after backend support:** saved selection/filter context, inclusion/status controls, provenance columns, count/preview, export action and file outcome. **Data now:** no report/export API; records endpoint alone is not a report service. **States:** no fake empty report list or disabled download without explanation; future errors must preserve selections and identify whether file creation failed. **Mobile:** text-first status now; future review/preview becomes single-column before download.

## Cross-screen content rules

Use “historical source” where applicable; distinguish registration date from source publication/retrieval date. Render `extracted`, `needs_review`, `human_verified` and `rejected` as full text with definitions. “Not reported,” “unparsed,” “unknown,” and numeric zero are not interchangeable. Source hash is inspectable but not the first thing a reader must parse. A future domain can use the same record/evidence skeleton only after its schema, source policy and API actually exist.
