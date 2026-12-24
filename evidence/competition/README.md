# AgriIntel AI — Codex competition evidence pack

This is the entry point to the repository-backed Codex Evidence Pack, not a raw chat export or final submission. It distinguishes verified repository artifacts from owner-reported evidence, summarized actions, and unavailable historical records. No score or unobserved model setting is claimed.

## Official judging criteria

| Criterion | Start here | Strongest supporting evidence |
|---|---|---|
| [Lifecycle Coverage and Depth — 30](./judging-criteria-matrix.md#lifecycle-coverage-and-depth-30) | [Official lifecycle map](./lifecycle-evidence.md) | [Chronological tracker](../lifecycle-tracker.md), [development log](../../docs/development-log.md) |
| [Codex Capability Use and Fit — 25](./judging-criteria-matrix.md#codex-capability-use-and-fit-25) | [Capability evidence](./codex-capabilities.md) | [Engineering cases](./engineering-case-studies.md), committed code and tests |
| [Model and Reasoning-Effort Discipline — 20](./judging-criteria-matrix.md#model-and-reasoning-effort-discipline-20) | [Model/effort log](./model-reasoning-log.md) | Owner-reported Milestone 16 record; explicit disclosure of missing history |
| [Working Result and Engineering Craft — 15](./judging-criteria-matrix.md#working-result-and-engineering-craft-15) | [Working result](./working-result.md) | [Runnable synthetic demo](../../docs/competition-demo.md), tests, [release readiness](../../docs/release-readiness.md) |
| [Problem Worth Solving and Originality — 10](./judging-criteria-matrix.md#problem-worth-solving-and-originality-10) | [Product requirements](../../docs/product-requirements.md) | [Research methodology](../../docs/research-methodology.md), [architecture](../../docs/architecture.md), UX research plan |

The [judging matrix](./judging-criteria-matrix.md) summarizes evidence, verified surviving commits, implementation/test files, and limitations for every category. Check commit references from the repository root with `git show <short-hash>`; a surviving related commit supports its own diff only and does not replace a pruned original reference.

The [benchmark and usability summary](./benchmark-usability-summary.md) preserves the automated Phase 18E.4 results and the internal Phase 18F assessment. It distinguishes execution success from answer accuracy and does not claim human validation.

Phase 19A also verified the public [PR #1](https://github.com/RIPU05/AgriIntel-AI-Public/pull/1): Codex first reported a branch-protection documentation finding, commit `ef4f77f` clarified that enforcement boundary, and the subsequent Codex review completed with no unresolved findings. The three successful public workflow runs are linked from [CI validation](../../docs/ci-validation.md).

## Lifecycle terminology

The confirmed official stages are **Understand, Plan, Build, Test, Review, Document, Ship, Automate**. The lifecycle map uses those exact labels; historical tracker wording is retained where it records authentic prior entries. Original commit references that cannot be verified after sanitization remain marked unavailable.

## Working result and publication boundary

The [local runnable guide](../../docs/competition-demo.md) uses clearly fictional synthetic data; genuine research data and uncleared source-derived material are excluded. The repository is now public at [RIPU05/AgriIntel-AI-Public](https://github.com/RIPU05/AgriIntel-AI-Public), and the published [v1.0.0 release](https://github.com/RIPU05/AgriIntel-AI-Public/releases/tag/v1.0.0) contains the source ZIP. This does not claim a hosted application or competition submission. See the [publication sanitization notice](../../docs/publication-sanitization-notice.md), [source-rights register](../../docs/source-rights-register.md), and [release readiness](../../docs/release-readiness.md). Earlier public exposure is not claimed erased from copies, forks, or caches.

The synthetic application-model smoke attempt returned HTTP 401 before a model response; it does not establish live model quality. The application API model configuration is distinct from the Codex models used during development. The Milestone 16 Codex setting is owner-reported; its original screenshot remains private and was not independently inspected. Historical settings and token usage are not inferred.

The repository and release URLs are now verified. The initial project commit is dated 1 December 2026, after the 27 November workshop date. The exact challenge-window dates are not present in this pack, so eligibility against that window remains unresolved.
