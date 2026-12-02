# Design-stage heuristic evaluation

This evaluates the **proposed** architecture, not an implemented interface or user-tested prototype. Ratings indicate design risk, not measured usability.

| Heuristic | Current proposal strength | Concrete weakness / mitigation |
| --- | --- | --- |
| Visibility of system status | Text status, historical qualifier, queue reason and import result are specified. | No total count in paginated list API: show returned-row count, not invented totals; announce loading and review outcome. |
| Consistency | Four goal-oriented workspace destinations and shared source/claim/review vocabulary. | “Explore” and “Reports” could mean more than current capability. Add page-level FPO scope labels; keep Reports unavailable until export is implemented. |
| User control | URL-owned filters, full-page deep links, return context and explicit review decisions. | Split pane could trap focus or lose scroll. Specify focus restoration and browser Back behavior; test it. |
| Error prevention | Proposed supported-source selector, hash guidance, evidence gate, duplicate block and review confirmation. | `/sources` omits registered-but-not-imported sources; add discovery before a general first-import picker. Import also lacks dry-run/row preview; explain requirements and preserve form on errors. |
| Recognition over recall | Evidence inspector brings source, locator, raw/normalized values and history together. | Long hashes and dense notes may overwhelm. Show human-readable source identity first; keep full hash available in provenance section. |
| Clear recovery | Filter clearing, retry without losing state, precise 400/409/422/503 guidance. | A 503 migration gate is not self-service and no read-only readiness signal exists; default genuine-data review controls to unavailable until a trusted gate is added, then route errors to administrator instructions. |
| Appropriate density | Split pane supports serial triage; full page supports deep evidence. | Too many table columns or badges could obscure names/status. Keep four essential fields visible, move detail to inspector and test density with users. |
| Accessibility | Canonical full-page detail, labelled status and keyboard/focus rules. | Split-pane implementation is more complex than this document can prove. Validate keyboard order, zoom and screen-reader announcements in a prototype. |
| Evidence transparency | Source identity, page/row, excerpt, raw/normalized values, reference period and event history are specified. | A source URL is not a document preview; clearly mark external access limits and avoid a fake embedded PDF. |

## Highest-risk design decisions to validate

1. **Navigation language:** compare `Explore / Sources / Review / Reports` with prior action labels in a task-based tree test. “Reports” may need to stay out of active nav until a real export path exists.
2. **Split-pane usefulness:** observe whether researchers can compare multiple claims faster without losing evidence readability; use full-page detail when width or assistive technology makes split view costly.
3. **Historical/verification comprehension:** ask users to explain whether an `extracted` historical listing is current or approved. If they misinterpret it, revise the first viewport before polishing the visual system.
4. **Import trust and recovery:** test whether a registered-source PDF hash requirement is understood and whether a mismatch message enables correction.
5. **Review integrity:** authentication and genuine-database migration are prerequisites for a trusted production review workflow; self-reported reviewer text must not be framed as identity assurance.

No usability findings, participant statements or accessibility audit results are claimed here. The next evidence is a low-fidelity prototype and observed tasks with real target users.
