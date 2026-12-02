# Interaction patterns and task flows

All interface patterns are proposals. The current API returns source metadata, raw row, normalized fields, excerpt, status and history; it does **not** return a PDF image or provide a document preview service.

## Signature evidence inspector: pattern comparison

| Criterion | A. Full-page record detail | B. Split-pane results + inspector | C. Contextual drawer |
| --- | --- | --- | --- |
| Research efficiency | Strong for deep reading, slower for adjacent records. | Strong for serial triage without losing result context. | Quick peek, but repeated opening/closing adds friction. |
| Information density | Highest readable width for long excerpt and history. | Balanced if inspector receives at least half the usable width. | Narrow; long evidence and raw/normalized comparisons suffer. |
| Compare records | Browser tabs/back, or explicit comparison later. | Adjacent result selection is easy; side-by-side claim comparison is still not built. | Weak; replaces context and can obscure table. |
| Accessibility | Simplest document/focus model. | Requires explicit pane headings, predictable focus and keyboard movement. | Modal semantics/focus trap can be burdensome for long research tasks. |
| Mobile usability | Strong as a single-column detail page. | Must collapse to a full-page route. | Often consumes the entire screen anyway. |
| Implementation complexity | Low. | Medium; URL-selected row, pane resizing and context restoration. | Medium; overlay, scroll locking and focus return. |
| Evidence readability | Best for full source metadata and history. | Good with a minimum width and expandable detail. | Lowest for long excerpts, hashes and event sequences. |

**Recommendation:** B as the desktop primary pattern, backed by A as the canonical URL and responsive fallback. Select a result → route to `/workspace/explore/fpos/[recordId]` while keeping list filters in the URL → show results and inspector side by side at wide widths. Direct links, narrow desktop, tablet and mobile use the same route as a full-page detail. Use C only for small supplementary explanations (for example status definitions), never as the only place to read evidence or make a consequential decision.

**Inspector hierarchy:** (1) record name, district, historical context and text status; (2) evidence locator and source title/publisher; (3) raw versus normalized fields with a visible “corrected” distinction; (4) source excerpt; (5) original URL, retrieval date, publication/reference-period note and SHA-256; (6) duplicate/conflict flag and review notes; (7) chronological verification history. A source URL is a link, not proof of an available local PDF. No faux PDF thumbnail or “view page” button until a lawful document-serving capability exists.

## Seven implementation-ready flows

Each flow uses the page and API contracts in [route-map.md](./route-map.md). “Success” describes the intended UI outcome, not a claim that the UI exists.

| Flow | Entry and objective | Steps and decision | Success / recovery / context | Microcopy and evidence rule |
| --- | --- | --- | --- | --- |
| **1. Visitor explores demonstration** | Public Home; decide whether the product is relevant. | Read one-line promise → follow genuine evidence trail → inspect historical scope/status → choose method or access status. Decision: is this source-backed research, not live intelligence? | Success: visitor can state supported domain and verification limit. If public example cannot be published, show a non-record method diagram and working Methodology link. Carry the example context between pages. | “Historical FPO sample; not a current-operations directory.” Do not style `extracted` as verified. |
| **2. Find FPOs by district** | Explore; locate district records. | Choose district from `GET /districts` → fetch `/records` with district/limit/offset → scan status/source → select row. Decision: which claim merits inspection? | Success: relevant list and evidence; 0 rows means no match, not no FPOs in the district. Clear filter/retry preserves other terms; URL keeps district and offset. | “No records match these filters.” Show source/reference-period context, not current coverage claims. |
| **3. Search an organisation** | Explore search or deep link; locate a name. | Enter name → submit/debounce cautiously → fetch `/records?search=` → inspect similar names and source locator → open one. Decision: is it the intended organization or a candidate? | Success: named record and source evidence. For no match, suggest clearing district/status; preserve search text on error/back. | “Names are normalized for search; inspect the raw listing before citing.” Do not silently merge similar names. |
| **4. Inspect a source claim** | Result row, queue item or direct record URL; assess evidential support. | Fetch `/records/{id}/evidence` and `/history` → compare raw/normalized values → read excerpt, page/row and source dates → optionally open original URL. Decision: supported, uncertain or conflicting? | Success: user can cite locator or identify a review need. 404 retains return path; unreachable external URL leaves stored evidence visible. Keep selected row and filters. | “Registration date is a row event date; the PDF list-as-of date is unknown.” No PDF preview claim. |
| **5. Import supported document** | Sources → Import; add reviewed rows from registered source. | Choose `source_id` from a genuinely supported-source list → choose review CSV/XLSX and matching PDF → enter `retrieved_on` → inspect limits/requirements → submit multipart → fetch import run. Decision: do both files match the registered source? | Success: import ID and inserted/skipped counts, route to queue. On 400/422, keep form selections where browser permits and explain hash/columns/size; an identical input returns the existing run, not a second dataset. First-import picker needs a new discovery contract or a clearly limited local configuration. | “Only registered sources are supported. The original PDF must match its recorded SHA-256.” No arbitrary URL/path field; no preview before upload is currently supported. |
| **6. Investigate uncertainty** | Review queue; resolve one claim. | Filter by district/status → open evidence → read reason/duplicate flag/history → decide request review, normalized correction, reject or approval → enter reviewer/reason and confirm evidence if required → submit. | Success: event shown with prior/new status; queue state updates. On 409/422, explain safeguard and retain draft; on 503, stop review writes and explain explicit migration. Preserve queue filters and selected record. | “Approval requires checked evidence and no unresolved duplicate.” Reviewer identity is self-reported; do not call it authenticated. A correction returns to `needs_review`. |
| **7. Export findings** | Proposed Reports or filtered Explore; carry traceable results out. | Review inclusion criteria/status → inspect selected evidence → choose provenance fields → request export **only after an endpoint exists**. Decision: include unverified historical claims? | Today: provide an honest unavailable state and documented CLI workflow; do not create a fake download. Future success requires a file with source, locator, period and status. Preserve filters/selection when leaving Reports. | “Workspace export is not yet available; local XLSX export uses the CLI.” Avoid implying published report storage. |

```mermaid
flowchart LR
  A[Explore: filtered FPO results] --> B[Select record]
  B --> C[Evidence inspector / full detail]
  C --> D{Evidence sufficient?}
  D -->|No| E[Review queue / correction]
  D -->|Yes, permitted reviewer| F[Explicit review decision]
  D -->|Research use| G[Finding with source and status]
  E --> C
  F --> C
  C --> A
```

## Flow optimization without hidden complexity

| Friction | Small design response | Constraint |
| --- | --- | --- |
| Repeated list/detail navigation | Desktop split pane; stable selected-row URL; browser Back restores exact filters and offset. | Full-page fallback remains canonical. |
| Search context disappears | URL-owned district, name, status and pagination state; return link includes only safe local parameters. | No arbitrary redirect URL. |
| Status is unclear | Plain-language label plus definition and reason; show historical qualifier near status. | Never rely on color or a badge alone. |
| Dates are conflated | Separate row registration date, source publication date, retrieval date and unknown reference period. | Missing ≠ zero or current. |
| Accidental review decision | Keep decision controls inside evidence context; require reason and explicit confirmation for approve/reject; show resulting status before submit. | Do not assume authentication or bypass API safeguards. |
| Unsupported upload | Show registered-source selector, accepted extensions/limits and PDF hash explanation before file choice. | Registered-but-not-imported sources are not exposed by `/sources`; resolve discovery before building a general picker. No arbitrary source registration or URL import. |
| Missing evidence | Display missing field and block approval in UI; retain raw values and link to source metadata. | API remains final authority. |
| Export dead end | Make Reports an honest capability/status page or omit it from enabled nav until export API exists. | CLI export is not an HTTP download. |

The flows have not been tested with users. Validate path labels, split-pane usefulness and evidence comprehension before visual design or implementation.
