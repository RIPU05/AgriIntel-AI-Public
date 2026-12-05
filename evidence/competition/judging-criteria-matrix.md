# Official judging criteria evidence matrix

No score is assigned here. The criteria, weights, and lifecycle terminology below are the official judging context supplied for this review. Evidence is limited to surviving repository records; a related commit is not represented as a pruned original commit.

## Lifecycle Coverage and Depth (30)

- **Strongest evidence:** the [eight-stage lifecycle map](./lifecycle-evidence.md) and [chronological tracker](../lifecycle-tracker.md) cover Understand, Plan, Build, Test, Review, Document, Ship, and Automate.
- **Supporting records:** [development log](../../docs/development-log.md), [requirements](../../docs/product-requirements.md), [methodology](../../docs/research-methodology.md).
- **Verified commits:** `0dfbda4` (project requirements/methodology), `9e68ae9` (product/UX planning), `0e379a3` (synthetic release automation), `a5e0019` (official-stage evidence index), `92ec53b` (sanitized root reference and unavailable-reference disclosure).
- **Implementation/test evidence:** [demo script](../../scripts/create_synthetic_demo.py), [demo tests](../../tests/test_competition_demo.py), and the domain test suites under `tests/`.
- **Limitations:** some original stage-specific references were pruned or unavailable and remain disclosed as such. Ship means release preparation only; public shipment is pending.
- **Judge route:** this matrix links directly to the map and tracker; the evidence-pack README also has a dedicated lifecycle link.

## Codex Capability Use and Fit (25)

- **Strongest evidence:** the [capability table](./codex-capabilities.md) and [six engineering cases](./engineering-case-studies.md) pair observed repository work with implementation/test artifacts and boundaries.
- **Supporting records:** [AGENTS.md](../../AGENTS.md), [development log](../../docs/development-log.md), [architecture](../../docs/architecture.md).
- **Verified commits:** `2dcfbe7` (FastAPI/API tests), `309d9bc` (crop API and regression tests), `9c2b541` (release security/read-only tests and frontend updates), `0e379a3` (demo automation/tests).
- **Implementation/test evidence:** [API](../../backend/agriintel/api.py), [crop tests](../../tests/test_crop_api.py), [auth tests](../../tests/test_operator_auth.py), [demo tests](../../tests/test_competition_demo.py), and the [typed frontend client](../../frontend/src/lib/api.ts).
- **Limitations:** surviving commits corroborate code and tests, not every historical tool invocation. Browser actions are summarized, and exact third-party skill invocation is not independently evidenced.
- **Judge route:** capability table and case studies are linked from the pack README.

## Model and Reasoning-Effort Discipline (20)

- **Strongest evidence:** the [model log](./model-reasoning-log.md) preserves the owner-reported Milestone 16 GPT-6-Sol / Medium record, its rationale, and the missing historical metadata.
- **Supporting records:** [AGENTS.md](../../AGENTS.md), [lifecycle tracker](../lifecycle-tracker.md), [AI architecture](../../docs/ai-intelligence-architecture.md), and [evaluation methodology](../../docs/ai-evaluation-methodology.md).
- **Verified commits:** `6688e77` records the owner-reported setting; `65a6dc1` adds a bounded synthetic evaluation harness; `3cab246` records an evaluation attempt that did not produce model output.
- **Implementation/test evidence:** [evaluation runner](../../backend/agriintel/ai/evaluation.py), [AI tests](../../tests/test_ai.py), and [evaluation fixture](../../tests/fixtures/ai_live_evaluation.json).
- **Limitations:** the screenshot remains private and was not independently inspected. Earlier Codex model/effort settings and token usage are unavailable. The application API's configurable model is not a Codex development model. No successful live AI evaluation is claimed.
- **Judge route:** the README links directly to the model log; the log explicitly distinguishes evidence from unknowns.

## Working Result and Engineering Craft (15)

- **Strongest evidence:** the [working-result summary](./working-result.md), [synthetic demo guide](../../docs/competition-demo.md), and [engineering cases](./engineering-case-studies.md) describe a reproducible, fictional local release and its constraints.
- **Supporting records:** [release readiness](../../docs/release-readiness.md), [publication sanitization notice](../../docs/publication-sanitization-notice.md), and [third-party notices](../../docs/third-party-notices.md).
- **Verified commits:** `9c2b541` (read-only/auth hardening and regression tests), `0e379a3` (fixture generator and tests), `4fba9cd` (resolved dependency lock/notices), `92ec53b` (final evidence-reference correction).
- **Implementation/test evidence:** [read-only database tests](../../tests/test_database_read_only.py), [auth tests](../../tests/test_operator_auth.py), [demo script](../../scripts/create_synthetic_demo.py), and [demo tests](../../tests/test_competition_demo.py).
- **Limitations:** historical test/build results are recorded, not rerun for this evidence update. The runnable release is local; no live URL or public shipment is claimed. Manual visual/accessibility review remains limited.
- **Judge route:** the README links to the runnable guide and working-result summary.

## Problem Worth Solving and Originality (10)

- **Strongest evidence:** the [product requirements](../../docs/product-requirements.md), [research methodology](../../docs/research-methodology.md), [architecture](../../docs/architecture.md), and [design research plan](../../docs/design/ux-research-plan.md) define an evidence-first agricultural research workflow without claiming validated market demand.
- **Supporting records:** [working result](./working-result.md) and [source-rights register](../../docs/source-rights-register.md).
- **Verified commits:** `0dfbda4` (requirements, architecture, methodology) and `9e68ae9` (product design and UX research planning); `2dcfbe7` is a later implementation reference, not evidence of user validation.
- **Implementation/test evidence:** [source/provenance models](../../backend/agriintel/models.py), [research API](../../backend/agriintel/ai/research.py), and [research integration tests](../../tests/test_research_integration.py).
- **Limitations:** no external researcher validation, measured impact, or comparative study is included. Product hypotheses remain hypotheses; no “first” or “only” claim is made.
- **Judge route:** the README links directly to requirements and methodology.

## Publication-preparation status

The independent clean clone at `AgriIntel-AI-Ship` was verified at HEAD `92ec53b` with 52 commits and no private backup/tool material in its cloned Git metadata. **GO for publication preparation** applies to that clean clone and its source-only release candidate. It does not mean the repository has been published: **Ship/publication remains pending** until a public repository/release actually exists. Historical original commit references that cannot be verified remain marked unavailable; surviving related commits above are supporting evidence only.
