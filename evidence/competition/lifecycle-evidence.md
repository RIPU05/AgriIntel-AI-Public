# Official eight-stage lifecycle map

The official submission form confirms these exact stage names: **Understand, Plan, Build, Test, Review, Document, Ship, Automate**. This map aligns authentic repository evidence to those terms; it does not assert that every stage ended in public release. Historical terms in the [lifecycle tracker](../lifecycle-tracker.md) are retained where needed to describe the work as it was recorded at the time. Historical commit references pruned or absent from the sanitized candidate are explicitly marked unavailable; no replacement IDs are inferred. The mapped sanitized root commit is recorded in the submission checklist.

## 1. Understand

- **Objective/activity:** define a defensible district-level research problem and inspect official-source access, granularity and rights. Codex read [requirements](../../docs/product-requirements.md), [methodology](../../docs/research-methodology.md) and [source audit](../../docs/source-acquisition-audit.md); browser/HTTP source inspection was an external tool, not a license grant.
- **Capability/evidence:** repository understanding and evidence-first source research; commits `commit reference unavailable in sanitized history`, `commit reference unavailable in sanitized history`, `commit reference unavailable in sanitized history`.
- **Challenge → decision → outcome:** fragmented official pages, blocked downloads and unknown reuse rights led to source-specific provenance and explicit unavailable states, not inferred nationwide coverage. **Limit:** source permissions and researcher validation remain open.

## 2. Plan

- **Objective/activity:** constrain scope, architecture, workflows and risks before implementation. Codex developed [UX research planning](../../docs/design/ux-research-plan.md), [workspace interaction architecture](../../docs/design/information-architecture.md) and [research architecture](../../docs/architecture.md).
- **Capability/evidence:** decomposition into milestones and domain boundaries; commits `commit reference unavailable in sanitized history`, `commit reference unavailable in sanitized history`, `commit reference unavailable in sanitized history`.
- **Challenge → decision → outcome:** FPO, crop, market and infrastructure have different measures and rights; the owner later froze feature scope and Codex kept them separate. **Limit:** no independent interviews or researcher validation are claimed.

## 3. Build

- **Objective/activity:** create the existing backend, frontend and four research workspaces, preserving source metadata and advisory review states. Examples: [API](../../backend/agriintel/api.py), [models](../../backend/agriintel/models.py), [typed client](../../frontend/src/lib/api.ts).
- **Capability/evidence:** Python/FastAPI/SQLAlchemy and Next.js/TypeScript multi-file editing; commits `commit reference unavailable in sanitized history`, `commit reference unavailable in sanitized history`, `commit reference unavailable in sanitized history`, `commit reference unavailable in sanitized history`, `commit reference unavailable in sanitized history`.
- **Challenge → decision → outcome:** genuine non-FPO schemas were unavailable, so workspaces fail closed and synthetic data is visibly isolated. **Limit:** no production deployment.

## 4. Test

- **Objective/activity:** validate provenance, zero/missing distinctions, gates, and UI behavior with isolated fixtures. [Regression tests](../../tests/), [demo verifier](../../tests/test_competition_demo.py) and the [Milestone 15 log](../../docs/development-log.md) record 119 original-workspace backend passes, 118 clean-copy passes, TypeScript/ESLint/build success and browser interactions. Debugging evidence is mapped here where it concerns reproducing defects and retesting fixes; the tracker preserves historical “Debug” wording.
- **Capability/evidence:** terminal execution, pytest, TypeScript tooling, and browser/Playwright checks; commits `commit reference unavailable in sanitized history`, `commit reference unavailable in sanitized history`, `commit reference unavailable in sanitized history`.
- **Challenge → decision → outcome:** schema-valid responses alone cannot establish agricultural truth, so tests include exact numeric, evidence and abstention checks. **Limit:** tests do not establish genuine statistical validity or full usability.

## 5. Review

- **Objective/activity:** assess rights, privacy, security, defects and diff scope. The [crop precision/conflict tests](../../tests/test_crop_api.py), [market tests](../../tests/test_market_api.py) and [security tests](../../tests/test_operator_auth.py) exposed issues that were reviewed and corrected; Codex also reviewed [source rights](../../docs/source-rights-register.md), [operator boundaries](../../docs/authentication-authorization.md) and the [release gate](../../docs/release-readiness.md).
- **Capability/evidence:** focused code review, rights/source-use analysis, authentication and reviewer-spoofing checks; commits `commit reference unavailable in sanitized history`, `commit reference unavailable in sanitized history`, `commit reference unavailable in sanitized history`.
- **Challenge → decision → outcome:** public availability was not treated as a reuse grant; public genuine-data release was marked **NO-GO**, with no genuine activation. **Limit:** owner/source-specific rights decisions and deployment security review remain manual.

## 6. Document

- **Objective/activity:** preserve decisions, methods, lifecycle evidence and runnable setup without raw private sessions. Codex updated [README](../../README.md), [development log](../../docs/development-log.md), [lifecycle tracker](../lifecycle-tracker.md) and [demo guide](../../docs/competition-demo.md).
- **Capability/evidence:** technical documentation and scoped Git history; commits `commit reference unavailable in sanitized history`, `commit reference unavailable in sanitized history`, `commit reference unavailable in sanitized history`.
- **Challenge → decision → outcome:** prior local artifacts and unobservable model settings required explicit caveats; the guide distinguishes fictional demo from restricted research. **Limit:** owner-approved screenshots and verified historical Codex model/effort metadata are still missing.

## 7. Ship

- **Objective/activity:** prepare a runnable release artifact and communicate how to start it locally. The [synthetic demonstration guide](../../docs/competition-demo.md) provides clean setup, fixture generation, private operator setup, loopback startup, walkthrough and shutdown instructions; its existing validation produced 268 fictional records.
- **Capability/evidence:** reproducible local setup and release-boundary documentation; commits `commit reference unavailable in sanitized history`, `commit reference unavailable in sanitized history`, `commit reference unavailable in sanitized history`.
- **Challenge → decision → outcome:** prepare a runnable synthetic source release rather than claim a live service or expose genuine research data. **Limit/status:** **public shipment is not complete**. No proposed public repository or release URL is claimed to exist, the original repository is owner-confirmed private, prior public exposure may persist in copies, and competition submission has not occurred.

## 8. Automate

- **Objective/activity:** make existing extraction, checks and demonstration repeatable. Source-specific [crop](../../backend/agriintel/crop_extract.py), [market](../../backend/agriintel/market_arrival_extract.py) and [infrastructure](../../backend/agriintel/infrastructure/) adapters feed guarded persistence and [automated tests](../../tests/); the [demo script](../../scripts/create_synthetic_demo.py) verifies 268 fictional records and refuses overwrites.
- **Capability/evidence:** bounded local Python automation and reproducible setup; commits `commit reference unavailable in sanitized history`, `commit reference unavailable in sanitized history`, `commit reference unavailable in sanitized history`, `commit reference unavailable in sanitized history`.
- **Challenge → decision → outcome:** automation must not bypass source rights, so genuine ingestion/verification stays gated while synthetic tests and setup run. **Limit:** no committed CI workflow, scheduled data refresh, automatic human verification or public deployment is claimed; these are optional, not required by the supplied official requirements.
