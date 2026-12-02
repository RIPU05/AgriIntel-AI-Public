# Art direction: publication outside, instrument inside

**Status:** proposed visual direction, not a tested interface or implemented frontend. The design must make an evidential argument before it makes a decorative one.

| Direction | Brand personality / distinctiveness | Research usability / density | Accessibility / mobile | Complexity / scale |
| --- | --- | --- | --- | --- |
| **A. Editorial Intelligence** | Authoritative, considered; strong editorial rhythm is distinctive if tied to real source material. | Excellent for public explanation and long-form method; too much whitespace/oversized display type would slow record work. | Clear reading order and one-column mobile translate well; asymmetric layout must not scramble DOM order. | Medium; scales as a communication layer, not as the workspace's table system. |
| **B. Research Studio** | Precise, investigative, credible through utility rather than visual spectacle. | Best for dense tables, provenance and side-by-side evidence; can feel dry if hierarchy is weak. | Full-page detail fallback and semantic tables are essential; split pane requires focus and zoom testing. | Medium; strong reusable base for future data domains. |
| **C. Intelligence Atlas** | Spatial, exploratory, potentially memorable. | Useful when actual district coverage and comparable geographic data exist; a map now would imply false completeness. | Maps need equivalent tables and keyboard paths; small-screen exploration is demanding. | High; should wait for geographic data quality and a real task case. |

## Recommendation and refinement

Adopt **Editorial Intelligence** for the public website, **Research Studio** for the research workspace, and reserve **Intelligence Atlas** for a later source-backed geographic feature. This is not three disconnected themes. Both current experiences share ink/paper/forest tokens, type roles, locator rules, status language and restrained dividers. The public site may use an asymmetric editorial grid and Source Serif 4 display; the workspace uses Inter-led density, a precise table and a stable evidence inspector. Atlas should inherit the same evidence system rather than introducing a new map aesthetic.

**Improvement over the starting recommendation:** avoid “editorial” becoming a giant hero with little substance and “studio” becoming a generic SaaS dashboard. The first public viewport should show a real claim's source-to-status trail; the first workspace viewport should show search, records and their uncertainty. Geographic visuals are not a branding shortcut: no choropleth or district heatmap until the data supports valid comparisons.

## Composition rules

- Use a 12-column public grid with one deliberate offset or margin annotation per major section; maintain a logical document order. The workspace uses an 8/12-column task grid with a fixed navigation rail and resizable evidence split, not decorative cards.
- Align names, dates, source locators and status text to stable baselines. Let long evidence excerpts breathe; do not truncate them to preserve symmetry.
- Use documentary devices sparingly: page/row locators, numbered sections, a fine rule between source and interpretation, and compact provenance notes. Do not simulate a scanned PDF or use a faux document preview.
- Imagery is optional. Prefer an authentic, permission-cleared source excerpt or a diagram of the evidence chain over stock fields, farmers, leaves or generated “agritech” scenes. Never make a synthetic research record look genuine.
- Hold the visual system at concept stage until tasks with real researchers test evidence readability, status comprehension and split-pane behavior.
