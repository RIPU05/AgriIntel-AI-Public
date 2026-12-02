# Proposed Next.js route and API map

Routes below are **proposed**, not implemented. Next.js route groups are organizational only; the URL column is the public path. A future domain may reuse the record-detail pattern without adding empty navigation today.

| Route group / URL | Page and hierarchy | Existing API contract | Missing capability or gate |
| --- | --- | --- | --- |
| `(site)/` `/` | Public Home | None required; curated static content only. | Genuine publishable example and public site itself. |
| `(site)/how-it-works` | How it works | None; explain current workflow accurately. | Public-safe walkthrough asset. |
| `(site)/methodology` | Methodology | None; static method with links to project documentation. | Public content review. |
| `(site)/about` | About / status | None. | Hosting/access policy. |
| `(site)/workspace` | Workspace entry/status | None; redirects only after a real workspace exists. | Hosted workspace, authentication decision. |
| `(workspace)/workspace/explore` | Explore → FPO results (only active domain) | `GET /api/v1/records?district=&review_status=&search=&limit=&offset=`, `GET /api/v1/districts`, `GET /api/v1/sources` to resolve `source_id` to title, `GET /api/v1/statistics` if a small scope count is justified. | Record rows contain `source_id`, not source title; no domain catalogue, total count, source filter or cross-domain search. |
| `(workspace)/workspace/explore/fpos/[recordId]` | FPO record, full-page deep link or wide-screen inspector | `GET /api/v1/records/{record_id}`, `GET /api/v1/records/{record_id}/evidence`, `GET /api/v1/records/{record_id}/history`. | No PDF page image/embedded source preview. |
| `(workspace)/workspace/sources` | Source catalogue | `GET /api/v1/sources`, `GET /api/v1/imports`. | No API to register an arbitrary source or query records by source. |
| `(workspace)/workspace/sources/[sourceId]` | Source detail | `GET /api/v1/sources/{source_id}`; import list can be filtered client-side only for a small local dataset. | No source-specific records endpoint or source file download. |
| `(workspace)/workspace/sources/import` | Supported import | `GET /api/v1/sources` returns only sources already persisted by an import; `POST /api/v1/imports` multipart: `source_id`, `retrieved_on`, `review_file` CSV/XLSX, `source_pdf` PDF; `GET /api/v1/imports/{import_id}`. | No endpoint enumerates registered-but-not-imported source IDs; first-import picker needs a backend contract or explicitly curated local configuration. No arbitrary registration, preview/dry-run or row-level validation report; 10 MiB review file/20 MiB PDF limits. |
| `(workspace)/workspace/review` | Review queue | `GET /api/v1/review/queue?district=&review_status=&limit=&offset=`, evidence/history endpoints, `POST /api/v1/records/{record_id}/review`. | Review writes return 503 on legacy DB; no read-only migration-readiness signal exists. Reviewer identity is self-reported. |
| `(workspace)/workspace/reports` | Proposed findings/export entry | Records query can support read-only selection prototype; existing XLSX export is CLI-only. | No report storage, filter-aware export endpoint or download API. Keep export unavailable. |

**URL state:** Explore uses `?domain=fpos&district=…&search=…&review_status=…&limit=…&offset=…`. `domain=fpos` is UI state, not an API parameter. Selecting a record keeps these filters in its detail URL or a safe encoded return state. Review queue uses only the filters its API supports; its default includes `extracted` and `needs_review`. Do not fabricate counts beyond returned pages: list and queue responses are arrays without a total-count field.

**Future domain extension:** treat `/workspace/explore/fpos/[recordId]` as the first instance of a domain-detail pattern, not a permanent FPO-only architecture. Enterprises, crops, infrastructure, markets and schemes would need their own evidence schema, source rules, search contracts and populated datasets before a domain selector or route becomes active. Do not create clickable placeholder pages for them now.

## Page contract checklist

| Page | Primary goal / information | Main and secondary action | Destination / empty and error state |
| --- | --- | --- | --- |
| Home | Understand FPO evidence-first scope in five seconds; see historical qualifier and one genuine example. | See evidence trail; read method. | How it works/Methodology. If example is unavailable, show method diagram, not a fabricated record; static content failure falls back to plain scope text. |
| How it works | Understand source → claim → review → finding, with boundaries. | Follow example; read detailed method. | Methodology or safe sample. If no publishable sample exists, omit example link rather than dead-end. |
| Methodology | Judge provenance and review standards. | Read rule; follow original documentation/source link. | About or workspace status. If an external source is unavailable, retain citation and explain access failure. |
| About / workspace entry | Understand project status and whether access exists. | View documentation; enter workspace only when available. | Workspace or repository/status. Empty state is “workspace not publicly available”; no fake sign-in. |
| Explore | Find FPO records by district/name/status; show source, period, review state, locator preview. | Open evidence; adjust/clear filters. | Record detail or Sources. Empty: distinguish no records from no filter match; error: retry without losing query state. |
| Record/evidence | Determine whether one claim is usable; show raw/normalized, source, excerpt, locator, history. | Inspect source evidence; secondary history/source link. | Source detail or back to filtered results. 404: record unavailable; source URL failure does not erase stored provenance. |
| Sources | Identify registered sources, their metadata and import runs. | Open source; secondary supported import. | Source detail/import. Empty: no registered sources; error: retry, no invented entries. |
| Source detail | Check title, publisher, URL, publication/retrieval dates, hash and reference-period note. | Open original URL with caution; secondary import matching file. | Import or catalogue. 404: return to catalogue; do not imply file can be previewed. |
| Import | Submit reviewed CSV/XLSX and matching registered PDF. | Import; secondary review requirements/help. | Import-run detail/queue. Empty: no selectable registered source is a capability gap, not evidence that none exists; error: retain form, explain 400/422/hash/size; no client file paths sent as values. |
| Review | Triage `extracted`/`needs_review` records using reason, duplicate flag and evidence. | Open evidence; secondary filter/history. | Record detail. Empty: no pending records or filters exclude them; 503: explain migration gate, no retry-as-approval. |
| Reports | Understand proposed findings/export task and its current absence. | No enabled export yet; secondary return to Explore or documented CLI method. | Explore/Methodology. Empty is capability unavailable, not “no reports found”; do not call an endpoint that does not exist. |

## Exact review request/response boundary

`POST /api/v1/records/{id}/review` accepts `action` (`request_review`, `correct`, `approve`, `reject`, `resolve_duplicate`), `reviewer`, `reason`, required `evidence_checked`, and optional `corrections` with `normalized_fpo_name`, `normalized_registration_date`, or `district`. It returns `{record, event}`. The queue returns record fields plus `review_reason`; evidence returns `{record, source}`; history returns ordered events including previous/new status and normalized-value snapshots. The UI must not infer authentication from the reviewer string or offer approval before evidence and migration prerequisites are met.

**First-import gate:** the current `/sources` response cannot discover a registered source before its first successful import. Do not build a picker from that response and claim it is complete. Add a read-only registered-source discovery contract in a later backend milestone, or use a deliberately single-source local configuration with that limitation visible.

**Review-readiness gate:** the current API has no read-only field/endpoint to tell a UI whether the real database was migrated; 503 is only returned on attempted review write. Until an authenticated deployment and readiness contract or trusted local configuration exist, do not expose enabled genuine-data approval controls.
