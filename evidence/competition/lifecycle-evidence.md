# Official eight-stage lifecycle map

The official submission form confirms these exact stages: **Understand, Plan, Build, Test, Review, Document, Ship, Automate**. The map relates authentic project artifacts to the stages; it does not imply that every stage ended in public release. Historical wording in the [lifecycle tracker](../lifecycle-tracker.md) remains where it records past activity. Commit IDs below are surviving, verified examples—not replacements for pruned originals. Other original references remain explicitly marked unavailable.

## 1. Understand

- **Activity/evidence:** established the district-level research goal, evidence rules, source boundaries, and product requirements in [requirements](../../docs/product-requirements.md) and [methodology](../../docs/research-methodology.md).
- **Verified commits:** `0dfbda4` added the requirements, architecture, schema, decisions, and methodology; `9e68ae9` added product-design and UX-planning documents.
- **Limit:** these artifacts establish the project framing, not independent researcher or market validation. Some original stage-specific commit references are unavailable after sanitization.

## 2. Plan

- **Activity/evidence:** planned user journeys, feature prioritization, UX research, and workspace interactions in the [design plan](../../docs/design/ux-research-plan.md) and linked design specifications.
- **Verified commit:** `9e68ae9` adds the product design brief, feature prioritization, and UX research plan.
- **Limit:** planned hypotheses are not user interviews or validated demand; no such activity is claimed.

## 3. Build

- **Activity/evidence:** implemented backend APIs/data models and later crop research APIs; release stabilization also updated frontend workflows. See [backend API](../../backend/agriintel/api.py), [models](../../backend/agriintel/models.py), and [typed frontend client](../../frontend/src/lib/api.ts).
- **Verified commits:** `2dcfbe7` adds the FastAPI/SQLAlchemy backend and API tests; `309d9bc` adds crop API/persistence safeguards and tests; `9c2b541` updates the existing workflows and regression tests.
- **Limit:** commits verify software changes, not agricultural validity, production deployment, or public data rights.

## 4. Test

- **Activity/evidence:** tested API contracts, numeric/provenance behavior, guarded workflows, and synthetic release setup. See [tests](../../tests/), [demo verifier](../../tests/test_competition_demo.py), and historical results in the [development log](../../docs/development-log.md).
- **Verified commits:** `2dcfbe7` includes API tests; `309d9bc` includes crop API/migration tests; `9c2b541` includes auth and read-only database tests; `0e379a3` adds demo fixture tests.
- **Limit:** the recorded baselines are historical, not fresh validation for this documentation update. Tests establish behavior on fixtures, not genuine statistical truth or complete usability. The tracker retains historical “Debug” terminology where applicable.

## 5. Review

- **Activity/evidence:** reviewed authentication, CSRF, read-only startup, source boundaries, and release risks. Relevant artifacts include [auth tests](../../tests/test_operator_auth.py), [read-only database tests](../../tests/test_database_read_only.py), and the [source-rights register](../../docs/source-rights-register.md).
- **Verified commits:** `9c2b541` adds/updates read-only and operator-auth tests and changes; `65a6dc1` adds synthetic-only evaluation bounds and tests.
- **Limit:** these are scoped engineering/privacy controls, not a production security certification or third-party rights grant. The clean clone is GO for publication preparation; this is not a claim that public publication has happened.

## 6. Document

- **Activity/evidence:** maintained requirements, methods, development history, lifecycle alignment, release instructions, and the [Codex Evidence Pack](./README.md).
- **Verified commits:** `0dfbda4` establishes project documentation; `a5e0019` updates the evidence index/checklist to the official stage terminology; `92ec53b` corrects the sanitized root reference and states how unavailable commits are handled.
- **Limit:** private raw conversations and unavailable original commit IDs are not reconstructed or inferred.

## 7. Ship

- **Activity/evidence:** prepared a source-only local release with setup instructions and an overwrite-refusing fictional fixture. See the [runnable demo guide](../../docs/competition-demo.md) and [working result](./working-result.md).
- **Verified commits:** `0e379a3` adds the fixture generator and tests; `4fba9cd` adds the resolved Python lock and third-party notices; `92ec53b` records the final evidence-reference correction.
- **Limit/status:** the public repository and `v1.0.0` source release are now verified. No hosted deployment or competition submission is claimed.

## 8. Automate

- **Activity/evidence:** committed repeatable synthetic-fixture generation and evaluation controls, plus the tracked [GitHub Actions workflow](../../.github/workflows/ci.yml); see [demo script](../../scripts/create_synthetic_demo.py), [demo tests](../../tests/test_competition_demo.py), and [evaluation runner](../../backend/agriintel/ai/evaluation.py). Public run evidence is recorded in the Phase 19A audit.
- **Verified commits:** `0e379a3` adds the 268-record synthetic fixture generator/verifier and tests; `65a6dc1` adds the bounded synthetic evaluation runner and tests.
- **Limit:** no scheduled refresh, automatic publication, or public deployment is claimed. The workflow validates changes but does not configure branch protection or required checks.
