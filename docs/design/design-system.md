# Proposed design system — specification, not implementation

The shared system connects an Editorial Intelligence public site to a Research Studio workspace. Values below are starting specifications for concept testing, not validated preferences or an accessibility audit. Machine-readable counterparts are in [design-tokens.json](./design-tokens.json).

## Color decisions and semantic roles

| Role | Token / value | Use and constraint |
| --- | --- | --- |
| Page background | `background.page` `#F5F5F0` | Paper, not a yellowed faux document. |
| Raised/reading surface | `surface.default` `#FFFFFF` | Evidence reading surface, forms, occasional card. |
| Soft surface / selection | `surface.subtle` `#DCE2DA`; `surface.selected` `#E3EFE8` | Mist is a gentle fill/divider only; selection also needs shape/text. |
| Primary / secondary text | `text.primary` `#202823`; `text.secondary` `#59655D` | Both pass normal-text contrast on Paper. |
| Muted metadata | `text.muted` `#59655D` | Do not lower opacity; use hierarchy/size, not low contrast. |
| Primary action | `action.primary` `#2D6950`, white text; hover `#142D25` | Canopy is an action color, not a universal “verified” signal. |
| Secondary action | White/Paper with Forest `#142D25` text and strong border | Not a pale disabled-looking button. |
| Functional border | `border.strong` `#6D7B70` | Required to identify fields/controls; subtle border `#DCE2DA` only separates nonessential regions. |
| Focus | `focus.lightSurface` `#1C5E93`; `focus.darkSurface` `#FFFFFF` with offset | Use a 2–3 px outline with clear separation. Blue on Forest is only 2.15:1, so do not reuse it there. |
| Information | `status.info` `#1D5276` on `#E7F1F8` | Informational note, not extracted status. |
| Success / verified | `status.verified` `#244D39` on `#E2EFE6` | Reserved for actual `human_verified` and successful operation feedback, with text. |
| Warning | `status.warning` `#704A13` on `#FFF0D4` | `needs_review`; original Amber `#A57326` is accent only because it fails normal text on Paper. |
| Error / rejected | `status.error` `#8E3434` on `#F9E6E3` | Rejected or failed action; original Clay `#A84646` may be an accent, not the only cue. |
| Disabled | `control.disabledBackground` `#ECEFEC`; text `#59655D` | Disabled reason remains in adjacent text; do not use opacity alone. |

**Research state mapping:**

| State | Background / text | Label and auxiliary cue |
| --- | --- | --- |
| `extracted` | `#E8EDF0` / `#344F5D` | “Extracted · not verified”; document/line cue, never a checkmark. |
| `needs_review` | `#FFF0D4` / `#704A13` | “Needs review” plus reason. |
| `human_verified` | `#E2EFE6` / `#244D39` | “Human verified” plus reviewer/event link. |
| `rejected` | `#F9E6E3` / `#8E3434` | “Rejected” plus reason/history. |
| duplicate candidate | `#EEE9F4` / `#5C3F72` | “Possible duplicate/conflict” plus comparison link; not a verdict. |
| unavailable | `#ECEFEC` / `#4D5650` | “Unavailable” plus why/alternative. |
| unresolved | `#F5EBDD` / `#744720` | “Unresolved” plus missing or unparsed field. |

Status chips use text and a small geometric cue where useful; the cue never replaces the word. `extracted` uses neutral blue-gray precisely to avoid a false verified-green association. Do not encode missing, not reported or zero with a shared dash.

### Measured contrast

Calculated with WCAG relative luminance (sRGB linearization and `(Llighter + 0.05)/(Ldarker + 0.05)`), rounded below to two decimals. Normal text target ≥4.5:1; large text and meaningful non-text boundaries ≥3:1. The thresholds come from [WCAG 2.2 contrast minimum](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum) and [non-text contrast](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast). Do not round a value up to claim a pass. These checks cover specified flat pairs only, not rendered font weight, antialiasing, adjacent colors, focus, charts, zoom or actual UI compliance.

| Foreground / background | Ratio | Design judgment |
| --- | ---: | --- |
| Ink `#202823` / Paper `#F5F5F0` | 13.82:1 | Normal text pass. |
| Ink / White | 15.12:1 | Normal text pass. |
| Secondary `#59655D` / Paper | 5.57:1 | Normal text pass. |
| White / Forest `#142D25` | 14.67:1 | Action/header text pass. |
| White / Canopy `#2D6950` | 6.47:1 | Primary action text pass. |
| Proposed Amber `#A57326` / Paper | 3.78:1 | **Fails normal text**; use dark warning text. |
| Proposed Clay `#A84646` / White | 5.79:1 | Text passes, but darker error token gives more margin. |
| Proposed Verified `#36634C` / White | 6.89:1 | Text passes; not used for extracted. |
| Strong border `#6D7B70` / White | 4.45:1 | Functional non-text boundary pass. |
| Mist `#DCE2DA` / Paper | 1.21:1 | **Fails functional boundary**; decorative divider only. |
| Focus blue `#1C5E93` / White; / Paper | 6.84:1; 6.25:1 | Focus indicator pass on light surfaces. |
| Focus blue / Forest | 2.15:1 | **Fails functional indicator**; use white offset outline on dark. |
| Selected Canopy / selected surface `#E3EFE8` | 5.47:1 | Selection mark/text pass. |
| Information `#1D5276` / `#E7F1F8` | 7.27:1 | Normal text pass. |
| Extracted `#344F5D` / `#E8EDF0` | 7.35:1 | Normal text pass. |
| Needs review `#704A13` / `#FFF0D4` | 6.97:1 | Normal text pass. |
| Verified `#244D39` / `#E2EFE6` | 8.07:1 | Normal text pass. |
| Rejected `#8E3434` / `#F9E6E3` | 6.49:1 | Normal text pass. |
| Duplicate `#5C3F72` / `#EEE9F4` | 7.30:1 | Normal text pass. |
| Unavailable `#4D5650` / `#ECEFEC` | 6.56:1 | Normal text pass. |
| Unresolved `#744720` / `#F5EBDD` | 6.68:1 | Normal text pass. |
| Disabled text `#59655D` / `#ECEFEC` | 5.26:1 | Readable even though inactive; explanatory text still required. |

## Typography

**Evaluation:** Manrope has a friendly geometric voice but its rounded forms push this product toward a common landing-page aesthetic; reject for now. Inter is a legible UI workhorse for forms/tables but not distinctive alone. Source Serif 4 gives public editorial headings and evidence quotations a research-publication tone; avoid it in dense tables. IBM Plex Mono clarifies hashes, page/row references and IDs, but should never carry long body text. Select **Inter + Source Serif 4 + IBM Plex Mono**; only the first two are routinely loaded, with Mono a small subset where used. Test mixed-script content and fallback behavior before production; this specification does not assert complete Indic-script coverage.

| Token / role | Family | Size / weight / line-height / tracking | Responsive behavior |
| --- | --- | --- | --- |
| `type.display` public display | Source Serif 4 | 48 px / 600 / 1.08 / -0.02em | 36 px ≤ tablet; 30 px mobile. Never used as workspace title. |
| `type.pageTitle` | Inter | 26 px / 650 / 1.2 / -0.015em | 22 px mobile. |
| `type.sectionTitle` | Inter | 18 px / 650 / 1.35 / -0.01em | 17 px mobile. |
| `type.body` | Inter | 16 px / 400 / 1.55 / 0 | 16 px all sizes. |
| `type.navigation` | Inter | 14 px / 600 / 1.35 / 0 | Same size; label remains visible. |
| `type.table` | Inter | 14 px / 400 / 1.45 / 0 | Mobile record list 15 px / 1.45. |
| `type.label` | Inter | 13 px / 600 / 1.35 / 0.005em | Same size; no all-caps overuse. |
| `type.metadata` | Inter | 13 px / 400 / 1.45 / 0 | Same size; contrast remains ≥4.5:1. |
| `type.caption` | Inter | 13 px / 400 / 1.45 / 0 | Same size; not a tiny footnote. |
| `type.number` | Inter | 14 px / 600 / 1.35 / 0; tabular numerals | Same size; align counts/dates in columns. |
| `type.evidenceRef` | IBM Plex Mono | 12 px / 500 / 1.45 / 0 | 12 px; wrap long hashes at safe boundaries, never clip. |
| `type.evidenceQuote` | Source Serif 4 | 16 px / 400 / 1.6 / 0 | 16 px; optional for readable original excerpts, not table cells. |

**Licensing and loading plan:** the official [Inter license](https://github.com/rsms/inter/blob/master/LICENSE.txt), [Source Serif 4 license](https://github.com/adobe-fonts/source-serif/blob/main/LICENSE.md), and [IBM Plex license](https://github.com/IBM/plex/blob/master/LICENSE.txt) state SIL Open Font License 1.1. When implementation begins, obtain versioned WOFF2 files from those upstream projects, retain their license/copyright notices, self-host with `font-display: swap`, preload only the truly critical Inter subset, and use system fallbacks while fonts load. Do not bundle files or claim distribution compliance until the actual files/versions and notices are checked. No fonts are installed by this document.

## Spacing and layout

Use a 4 px base: `0, 4, 8, 12, 16, 24, 32, 48, 64, 96` px. Public page margins: 24 px mobile, 40 px tablet, 64 px desktop; maximum content width 1200 px with a narrower 760 px reading column. Public grid: 12 columns desktop, 6 tablet, 1 mobile; gutters 24/20/16 px. Workspace: 224 px sidebar, 56 px header, 24 px page inset desktop, 16 px tablet, 12 px mobile; content max 1600 px. Evidence split starts at 55% results / 45% inspector, with inspector min 420 px and preferred 520–680 px; collapse to full-page detail below 1024 px or whenever either pane would be unreadable. These are testable starting points, not guaranteed breakpoints for all languages/zoom levels.

Research row target: 48 px minimum in compact mode, 60 px comfortable; 12 px vertical cell padding and 16 px horizontal; let wrapped names increase height. Form control min height 44 px, vertical field gap 16 px, group gap 24 px. Workspace section gap 24–32 px; public sections 64–96 px. Do not nest more than two bordered surfaces without a clear semantic reason. A card is appropriate for one independent source, import result or empty state—not for every statistic, field, navigation item or table row.

## Shape, surfaces and motion

Radii: 0 px for data rules/table edges, 4 px for inputs/buttons, 8 px for occasional independent cards/dialogs; no pills except compact status labels if the text remains readable. Borders: 1 px structural, 2 px selected/active or important field boundary. Decorative dividers may use Mist; required control boundaries use Strong border. Shadows: none in normal workspace; one subtle elevation for menus/dialogs only (`0 8px 24px rgba(20,45,37,.12)`). Focus: 2–3 px outline with 2 px offset, never removed. Selected row: pale green surface plus 2 px Canopy start rule and `aria-selected`; hover: subtle surface shift without changing status meaning. Disabled: distinct surface/text plus explanatory text, never opacity alone.

Motion is functional: panel transition 160 ms, menu/dialog 120 ms, filter-result feedback 120 ms; no delayed navigation. Honor `prefers-reduced-motion: reduce` with zero-duration transitions and no content motion. Avoid parallax, scroll reveal, animated counters or “AI thinking” effects.

## Data visualization rulebook

| Question | Preferred form | Guardrail |
| --- | --- | --- |
| Exact record distribution by district | Table for small counts; horizontal bars if comparison helps. | Label count as records in the current dataset, not FPO population. Show denominators and filters. |
| Research status distribution | Small labelled number set or horizontal bars. | Use status names and counts, never color-only pie wedges. |
| Import summary | Inserted/skipped/total numbers and an exceptions table. | Current import endpoint returns counts but not row-level error report; do not invent it. |
| Data completeness | Field-level table with missing/not reported/unparsed categories; bars only with a defined denominator. | Do not equate null with zero. Requires new aggregate computation beyond current statistics endpoint. |
| Source coverage | Source list/table and provenance notes. | A source count is not geographic coverage. |
| Future geographic exploration | Map only for validated comparable geographic data plus a table alternative. | No map for the current 15-row historical sample as if it represented district agriculture. |
| Change over time | Line chart only when comparable dated series exists. | Registration dates do not establish current activity or a longitudinal trend. |

Charts inherit semantic status colors only where the same states are shown, provide direct labels and accessible tabular alternatives, and cite source/period. A number or table wins when it answers the question more clearly.
