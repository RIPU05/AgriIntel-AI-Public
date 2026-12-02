# Information architecture — proposal, not implemented UI

## Scope and organizing model

AgriIntel AI has two connected experiences. The **public website** explains purpose, scope, evidence method and current access. The **research workspace** organizes source-backed research tasks. Historical FPO records are the first implemented domain; agricultural enterprises, crop production, infrastructure, markets and schemes are future domain types, not populated navigation destinations.

The underlying model is **source → record/claim → evidence → review event → finding/export**. A district is a cross-cutting filter, not a separate database silo. A source can lead to many records; a record links back to one registered source and its complete review history. A report should carry source, period and status for every included claim.

## Public website

| Page | Responsibility | Entry / relationship |
| --- | --- | --- |
| Home | State what the product does in five seconds, show one genuine historical evidence trail and current limitations. | Search/referral entry → How it works, Methodology, About; workspace entry only when an accessible workspace exists. |
| How it works | Explain source registration, extraction/normalization, human review and traceable output with an annotated example. | From Home; links to Methodology for rules and to a sample record only if a safe public sample is actually published. |
| Methodology | Describe provenance, missingness, historical dates, permitted sources, conflict handling and verification boundaries. | From navigation and evidence-example footnotes. |
| About the project | Describe project stage, implemented FPO scope, planned domains and contact/repository route if available. | From navigation/footer; avoids pretending a public service is live. |
| Research workspace entry | Clearly explain local-only status and available access path. | Header CTA may lead to a status/entry page now; direct workspace launch only after hosting, access and authentication decisions. |

**Primary public navigation:** Home (logo) · How it works · Methodology · About. The workspace entry is a distinct action, not a fifth content category. **Secondary navigation:** source/method footnotes, project status and accessibility/help links in context/footer. No “Product,” “Solutions,” “Platform,” or domain mega-menu without content.

## Research workspace

| Primary item | User goal | Key destinations | Current capability boundary |
| --- | --- | --- | --- |
| **Explore** | Find and compare source-backed records. | FPO results → record/evidence detail; district/name/status filters. | Only historical FPO data exists. Future domain types are architecture placeholders, not active tabs. |
| **Sources** | Know what a claim came from or add a supported input. | Catalogue → source detail → supported import; import-run detail. | Sources are pre-registered; arbitrary registration and PDF preview are absent. |
| **Review** | Triage uncertainty and inspect decisions. | Queue → record evidence → history/decision. | Reviewer names are self-reported; genuine DB needs explicit migration before write actions. |
| **Reports** | Assemble and export defensible findings. | Proposed findings list/export setup. | No workspace report or export API; existing XLSX export is CLI-only. Do not enable a nonfunctional export control. |

**Secondary navigation:** within Explore, filters and a current FPO scope label; within a record, Evidence · Review history as in-page sections; within Sources, Catalogue · Import supported file as local actions. Do not create top-level “Dashboard,” “Data quality,” “History,” or separate domain sections yet. Status explanations and methodology links are contextual help, not primary navigation.

### Comparison with previous proposal

The prior labels—**Find records · Review uncertainty · Add a source · Export findings**—are exceptionally clear actions. **Explore · Sources · Review · Reports** are shorter, more stable containers as future domains grow, and keep source catalogue and import together. The cost is ambiguity: “Explore” can sound broad, “Reports” can imply unsupported generation, and “Review” can imply trusted identity. Mitigation: pair each label with a task-specific page heading and action; show “FPO records” and “historical” in Explore; label Reports as unavailable until export capability exists; gate review writes. Validate both structures in a tree test before implementation.

## Navigation behavior

- **Entry points:** public referral → Home; direct deep link → the requested page with scope/status intact; workspace launch → Explore FPO records (not a KPI dashboard); review links → queue or a specific record; source links → source detail.
- **Breadcrumbs:** omit on public Home and workspace top-level pages. On detail pages use `Explore / FPO records / [record name]` or `Sources / [source title]`; breadcrumb back to results preserves district, search, status, limit and offset. On mobile, show a compact “Back to results” with retained context. Do not use a breadcrumb to falsely imply that the district is a parent page.
- **Contextual links:** record → source, evidence, history and queue when relevant; source → its records only after a source-filter endpoint exists (otherwise link to catalogue or a clearly labelled unfiltered Explore); review queue → record inspector; report item → record evidence. External original URL is clearly marked and opens with destination context.
- **Location state:** filters and selected record are URL-addressable; detail routes retain a safe return query (not an arbitrary redirect). Browser Back closes an inspector and returns to the exact result set. Refresh or direct link opens the same record in full-page mode.
- **Unavailable states:** future domains are described on About/coverage pages, not shown as enabled empty modules. Reports may be a documented route, but no export action appears until a real backend path exists. Review write controls default to unavailable for genuine data until trusted deployment configuration or a new read-only readiness contract confirms both migration and identity prerequisites; the current API only reveals migration failure after a write attempt (503).

This architecture is a design-stage recommendation. No navigation has been usability-tested and no frontend route exists yet.
