# Core user journeys — proposed experience, not observed behavior

These journeys are design hypotheses grounded in implemented API/CLI capabilities. The public website and workspace UI do not yet exist. “User” actions below describe a proposed interface unless a backend/CLI capability is named.

## 1. First-time visitor: understand the product

**Path:** homepage headline → genuine evidence-trail example → historical scope and review legend → method → optional workspace/repository entry when available.

**Decision:** is this relevant and trustworthy enough to investigate? **Friction/confusion:** “AI” or attractive charts may imply live, verified, nationwide intelligence. **Feedback/prevention:** put “historical FPO sample” and status meanings beside the example; do not offer a dead “Start researching” button. **Trust moment:** show exact publisher, source locator and unresolved status before benefits copy.

## 2. Researcher: find district-level records

**Path:** Find records → select district or search FPO name → scan results with period/status/source → open a record → compare details.

**Decision:** which result is usable for the research question? **Friction:** similar names, long names, and records from a historical list may look current. **Feedback/prevention:** show result count, active filters, stable sorting, no-results explanation and visible historical label; avoid truncation-only names. **Trust moment:** one click from row to page/row and raw values. The current API supports FPO district/name/status filtering, not a complete district profile.

## 3. Researcher: import source documents

**Path:** Add a source → identify an already registered source → select matching original PDF and reviewed CSV/XLSX → see size/hash and required-column expectations → preview result counts/errors → import → inspect new exceptions.

**Decision:** is the input the intended source and safe to import? **Friction:** a hash mismatch can appear arbitrary; the current API does not register arbitrary new sources. **Feedback/prevention:** explain the registry and PDF fingerprint before upload, preserve the selected files on validation failure, show exact row-level issues when available, and identify byte-identical import as already processed. **Trust moment:** source identity and hash remain visible in the import summary. The guided UI and preview are proposed; the backend currently validates and imports without a preview screen.

## 4. Reviewer: investigate uncertain information

**Path:** Review uncertainty → filter by district/status → open a flagged record → inspect raw row and candidate conflict → compare evidence → correct normalized value, reject, or explicitly approve if safeguards pass → inspect the event.

**Decision:** is the evidence sufficient, or must the claim remain unresolved? **Friction:** `needs_review` can mean a missing date, damaged text or possible duplicate. **Feedback/prevention:** show reason and duplicate flag in queue, explain blocked approval, require reviewer/reason/evidence confirmation, and preview old/new normalized values. **Trust moment:** after correction, the record remains unverified until a separate approval. **Gate:** do not enable genuine-data approval before the explicit database migration and an acceptable identity model; current reviewer names are self-reported.

## 5. Reviewer: inspect source provenance

**Path:** record → evidence panel → source title/publisher/URL/retrieval date/hash → PDF page and row → raw excerpt and original row → normalized value and full history.

**Decision:** does the source support this exact name, geography and date? **Friction:** original URL may be inaccessible; a PDF registration date is not a list-as-of date. **Feedback/prevention:** distinguish source publication date (possibly unknown), retrieval date, row event date and current status; mark unavailable source files explicitly rather than silently omitting them. **Trust moment:** show the raw-to-normalized difference and who made each review decision. The existing API returns provenance, but a PDF viewer/side-by-side interface is proposed.

## 6. Researcher: export findings

**Path:** filter records → inspect status and period → choose fields/output → preview count and uncertainty warning → export with provenance columns → verify file summary.

**Decision:** include unverified claims or restrict to verified ones? **Friction:** a clean spreadsheet can hide uncertainty. **Feedback/prevention:** default to visible status/source columns, make inclusion of unverified records explicit, label historical scope, and show exact exported count. **Trust moment:** each row retains source and locator. XLSX export exists through the CLI; a workspace export endpoint, filter-aware export and UI are future design/implementation work.

## Cross-journey interaction rules

- Every claim link should retain the user’s district/search context when returning to results.
- Empty states explain whether no records exist, filters excluded them, or a domain is not yet supported.
- Missing, not reported, unparsed and zero have distinct labels and must not collapse into a blank dash.
- Review actions are never implied by navigating, opening evidence, or accepting an AI suggestion.
- Proposed designs should be tested with real researchers before building a broad navigation system.
