# Responsive and accessible interaction behavior

This is a design specification to test during implementation, not a claim of audited accessibility. A research table and evidence inspector must remain usable without hover, a mouse, or wide-screen layout.

| Context | Results and navigation | Inspector and actions |
| --- | --- | --- |
| Desktop / wide | Four goal-based primary items; filter bar and readable table. Selected row and inspector share the page; avoid shrinking evidence below a usable reading width. | Inspector is a URL-backed region with its own heading; allow full-page expansion. Review controls remain beside evidence, not floating over the table. |
| Tablet / intermediate | Reduce nonessential columns; keep name, district, status and source/locator. Filters may wrap or open a labelled filter panel with applied-state summary. | Prefer full-page detail if split pane makes either side cramped. Back returns to exact filters and scroll context. |
| Mobile / narrow | One primary navigation control with visible active destination; results become structured list items, not a miniature table. Search and selected filters remain visible. | Canonical full-page record detail, ordered claim → evidence → source → history. Consequential actions appear after evidence; avoid a narrow modal drawer. |
| Keyboard only | Skip link, logical landmark order, visible focus, Enter/Space activation, no row that is clickable only by pointer. Filter submit/clear controls are explicit. | Selecting a row focuses the inspector heading; closing/back restores focus to the originating row. Review confirmation is keyboard-operable and never fires on focus/selection. |
| Screen reader | Table headers or list labels expose field meaning; result count and filter changes are announced politely. “Needs review” and historical context are text, not icons alone. | Inspector heading announces record identity; raw and normalized values have distinct labels; source URL, page/row, hash and history are readable in order. Errors are associated with their fields and summarized near the form heading. |

## Interaction requirements

- **Focus management:** on route navigation focus the page heading; in split-pane selection focus the inspector heading, but retain a direct “Back to results” control. After a saved review event, announce the new status and event ID without unexpectedly selecting another record.
- **Filters and search:** labels remain visible, applied filters are removable by keyboard, and URL state survives refresh/back. Do not debounce in a way that repeatedly steals focus or makes results jump without an announcement.
- **Tables:** preserve semantic headers on desktop; a mobile item must repeat field labels. Long FPO names and excerpts may wrap. Avoid horizontal scroll as the only way to reach status or source.
- **Status and uncertainty:** include a status word and short explanation; duplicate/conflict flags need text. Do not use color alone. Missing, not reported and zero must be spoken distinctly.
- **Forms and errors:** review and import errors identify the field and correction; retain entered text and file selections where browser security permits. Provide actionable messages for 400, 404, 409, 422, 503 and network failure. Never suggest that retrying a blocked approval bypasses evidence requirements.
- **Consequential decisions:** approve/reject/resolve-duplicate require a deliberate action with reason and evidence confirmation where required by API. Show old/new values for correction; warn that a correction invalidates prior verification. A confirmation step should restate the record and resulting status, not add a generic “Are you sure?” click.
- **Motion and contrast:** no essential animation; honor reduced-motion preference. Final visual system must be checked for contrast, focus visibility and 200%/400% zoom without losing evidence or controls.
- **External source links:** identify external destination and do not assume it is accessible. The API does not serve a PDF preview; no visual affordance should imply one.

Test these behaviors with keyboard and screen-reader users alongside researcher usability sessions. No accessibility test has yet been conducted for a frontend, because no frontend exists.
