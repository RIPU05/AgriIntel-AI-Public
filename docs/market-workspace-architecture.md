# Market Intelligence workspace architecture

Milestone 12D.3 adds the read-only `/workspace/markets` route and the full evidence route `/workspace/markets/arrivals/[id]`. The workspace is an evidence browser for historical annual market arrivals; it is not a mandi-price, current-trading, crop-production or forecasting interface.

## Data boundary

The page calls the typed read-only market API for readiness, arrivals, evidence, districts, commodities, statistics and published totals. It does not query SQLite directly, migrate a database, fetch a source URL, call RajKisan, or call OpenAI. The genuine unmigrated database therefore renders **Market dataset not yet available** and never substitutes demo rows.

An ignored, separately configured SQLite file is used only for browser validation. Its rows are fictional, its source metadata is fictional, and the interface displays **SYNTHETIC DEMONSTRATION DATA**. It must never be copied into the genuine database or committed.

## Evidence presentation

The desktop view uses a compact observation table beside an evidence inspector. District, commodity/category, reference period, arrivals, unit, review state and source locator remain visible in the table. The inspector retains raw and parsed values, source identity, period, geographic and category scope, page/table/row/column locators, warnings, quality issues and the complete source fingerprint behind a shortened disclosure.

At narrow widths the table is replaced by compact research-record cards. Each card keeps district, commodity, period, value, unit, review status and an evidence-detail action. The full evidence route is used for mobile detail rather than forcing a desktop split pane into the viewport.

## Filtering and URL state

Filters are GET-backed and remain in the URL: district, commodity/category, reference period, unit, statistical measure, source ID, category level, review status and pagination offset. Selection is also URL-backed, so refresh, back navigation and evidence-detail return preserve research context. API limits remain bounded and the UI uses one-record lookahead for pagination.

## Comparison safety

The comparison section displays only backend-produced district-sum versus published-TOTAL results with matching period, unit, measure and category scope. Individual commodities are never added to a published TOTAL. Duplicate logical cells or same-source conflicting claims with the same logical location suppress comparisons and return an explicit limitation; a valid response schema is not treated as factual verification.

Decimal values are preserved as exact text alongside the database numeric compatibility column. API statistics and published totals use the exact decimal text when present, preventing SQLite floating-point coercion from changing high-precision research values.

## Responsive validation

The implementation uses bounded content containers, a table wrapper only where the table genuinely requires it, minimum-width-safe grid/flex children and a mobile record-list breakpoint. Validation records actual viewport, client and scroll widths plus element rectangles at 1440, 1280, 1024, 768, 390 and 360 CSS pixels. A zero document overflow result is not treated as sufficient if an inner container clips content; the list, filter form and inspector are checked separately.

## Operational restrictions

Normal startup excludes market tables. Market persistence requires an explicit migrated target plus explicit persistence and source-use authorization. No frontend action writes market data. Synthetic screenshots and databases remain ignored private artifacts; raw restricted source documents, credentials, genuine databases and raw evaluation outputs are not staged.
