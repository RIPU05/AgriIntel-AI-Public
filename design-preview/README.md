# AgriIntel AI visual playground

From the repository root, launch with the existing Python environment:

```powershell
.\.venv\Scripts\python.exe -m http.server 8080 --bind 127.0.0.1 --directory design-preview
```

Open `http://127.0.0.1:8080/` for the selector. The static pages under `concept-a/`, `concept-b/`, `concept-c/` each have `index.html` and `workspace.html`; `design-system/index.html` is the shared specimen. No Next.js or backend connection is involved.

**A — Editorial Intelligence:** publication-inspired asymmetry, numbered sections and a larger evidence reading surface. **B — Research Studio:** product-first homepage, compact table and strongest desktop split-pane task flow. **C — Field Intelligence:** original abstract district-index composition and domain-aware field-note rhythm; it is **not** a map or geographic dataset.

| Concept | Design review trade-off |
| --- | --- |
| A | Most distinctive and credible editorial introduction; excellent evidence readability, but its workspace spends more vertical space on framing. Mobile reflows cleanly; implementation is moderate. |
| B | Clearest product explanation and most efficient dense workspace; table/inspector hierarchy and accessibility are straightforward. It is less visually unusual than A, but lowest-risk to implement. |
| C | Strongest agricultural research personality without fake maps; good source/place narrative, but geographic metaphor could still be mistaken for coverage and needs careful user testing. Its abstract layout is more complex. |

**Design recommendation for comparison, not final selection:** test A's public storytelling with B's workspace task efficiency; retain C as an alternative if users value its field identity and understand that the geometry is not a map. The project owner should choose after reviewing the live pages.

All workspace records, districts, source text, locators and event notes are **illustrative interface fixtures**, visibly labelled on every page. They are not real FPOs, source evidence, or research claims. Search, district selection, record inspection, source metadata and section navigation operate locally in the browser. Review actions, import, reports/export, authentication and PDF preview are intentionally not simulated as functioning services.

`shared/design-tokens.json` is an unchanged copy of `docs/design/design-tokens.json`; `shared/preview.js` loads it to set CSS variables. Before changing tokens, refresh the copy and compare SHA-256 hashes. Fonts are requested from Google Fonts only when network access is available; otherwise the declared Georgia/system-ui/monospace fallbacks render. No font binaries, photos, logos, or third-party scripts are bundled. Inter, Source Serif 4 and IBM Plex Mono use SIL Open Font License 1.1; [official license sources](../docs/design/design-system.md#typography) and the future self-hosting plan are documented in the design system. This is a local concept exercise, not a production site or accessibility certification.

Genuine browser screenshots from this milestone are local and Git-ignored under `../evidence/screenshots/`; they are not source assets and are not required to run the playground.
