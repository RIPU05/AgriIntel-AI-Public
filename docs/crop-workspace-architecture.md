# Crop Intelligence workspace architecture

## Boundary

`/workspace/crops` is a server-rendered, read-only research workbench over the typed crop API. It does not read SQLite directly, create schemas, persist observations, fetch arbitrary URLs, call OpenAI, or serve the private Rajasthan PDF. The genuine legacy database therefore renders an explicit unavailable state until an approved crop schema and dataset exist.

## Routes

- `/workspace/crops`: URL-backed filters, readiness disclosure, observations table, pagination, compatible district comparison and inline evidence inspector.
- `/workspace/crops/observations/[id]`: readable evidence detail route with return-to-context links and keyboard focus on the page heading.

The workspace navigation adds Crop Intelligence while retaining Ask AgriIntel, Explore, Sources, Review and Reports.

## API integration

The server-only client in [api.ts](../frontend/src/lib/api.ts) calls the crop readiness, observation, evidence, district, category, statistics and published-total routes. It uses only supported backend parameters. Response types preserve source numeric text separately from Decimal-normalized values; a literal `0` is rendered as `0`, while null is rendered as `Unresolved` or `Not reported`.

## Research behavior

Filters are ordinary GET parameters and survive back/forward navigation, pagination and evidence inspection. State-total rows are not included in ordinary district queries. Individual crops and the combined `TOTAL` category are visibly labelled and never summed together. The comparison strip renders only when returned rows share one crop, reference period, season, measure and unit; otherwise no chart is shown. The table alternative remains available below the comparison.

## Availability and synthetic testing

The genuine database currently reports `crop_schema_not_installed`, so no genuine crop observations or prepared candidate counts appear. Synthetic testing uses the ignored `data/local/agriintel-crop-12c3-demo.sqlite3` fixture generated through the guarded schema path. The UI displays a persistent `SYNTHETIC DEMONSTRATION DATA` disclosure and the fixture is not the ordinary application default.

## Accessibility and responsive behavior

The table has semantic headers and a caption; controls are labelled; rows and evidence links are keyboard-operable; status uses words and a geometric cue rather than color alone; focus moves to the selected inspector heading or detail-page heading. At narrow widths the table remains horizontally contained within its panel and the evidence route becomes the readable detail surface. Browser validation measured actual inner widths of 1440, 1280, 768 and 390 pixels with no document overflow.

## Rights and limitations

The Rajasthan publication has unresolved redistribution rights. The workspace does not offer crop export, source-document preview, external AI processing, genuine persistence, or productivity/yield claims. Visual cell-by-cell source comparison remains an open research task because the automated PDF browser host could not provide reliable targeted cell inspection.

## 12C.3A responsive refinement

The prior mobile clipping was caused by applying the desktop table's fixed minimum width and split-pane assumptions to narrow viewports. The filter grid also retained multiple columns until too late, while long breadcrumb, notice and evidence strings were not consistently allowed to wrap. The skip link was positioned as focused even when not keyboard-focused.

At widths up to 900px the desktop table and inline inspector are replaced by compact observation records; each record retains district, crop/category, period, production, unit, review status and a link to the full evidence route. Filters and scope metadata stack at 600px, long evidence metadata wraps, and the desktop table remains scrollable only inside its bounded wrapper. The skip link is visually hidden until focus and the crop page main element is focusable after activation. Fingerprints are shortened in the inspector with the complete value available in an accessible disclosure. Browser checks covered 1440, 1280, 1024, 768, 390 and 360px; mobile descendant overflow was absent and desktop table overflow was confined to its intentional wrapper.
