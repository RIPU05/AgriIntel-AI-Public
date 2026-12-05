# AgriIntel AI

AgriIntel AI is an evidence-first local agricultural research MVP. Its existing workspaces support research workflows for FPOs, crop production, market arrivals and agricultural infrastructure. Source identity, original and normalized values, units, reference periods and review states are modeled separately. Ask AgriIntel is deterministic and read-only; live model quality is not established by this release.

## Runnable synthetic demonstration

Use the [competition demonstration guide](./docs/competition-demo.md) for clean Python/Node setup, one-command fixture generation, private operator credential setup, loopback startup, the existing-feature walkthrough and safe shutdown. The isolated fixture has **268 entirely fictional observations** across the six existing observation families. It requires no private dataset, government PDF, genuine database or external AI request. The generated database and all temporary credentials remain outside Git.

## Genuine research and access boundary

Genuine source-derived records, tables, excerpts and unapproved work-sample material are excluded from this publication copy. Public source citations and rights status are retained where useful; see [source rights](./docs/source-rights-register.md). The ordinary API starts in existing-file read-only mode, and operator authentication does not override source-use, migration, review-write, import, export or external-AI gates. There is no default operator password.

See [release readiness](./docs/release-readiness.md), [publication audit](./docs/publication-audit.md), [source rights](./docs/source-rights-register.md), [operator security](./docs/authentication-authorization.md) and the [research architecture](./docs/architecture.md). This separate candidate's history has undergone source-content sanitization; the original repository is owner-confirmed private, but prior public exposure may persist in copies. No genuine migration or import is part of the documented demo setup.

## Validation and development evidence

From the repository root, after installing the test environment described in the [demo guide](./docs/competition-demo.md):

```powershell
.\.venv\Scripts\python.exe -m pytest -q
cd frontend
npm.cmd run typecheck
npx.cmd eslint src
npm.cmd run build
```

The [AGENTS.md](./AGENTS.md) policy, [development log](./docs/development-log.md) and [lifecycle tracker](./evidence/lifecycle-tracker.md) preserve the evidence-first process. Private screenshots, source documents, imports, exports, credentials and local databases are ignored. The approved public GitHub release and Codex Evidence Pack are published; competition submission has not been performed here.

The [continuous validation guide](./docs/ci-validation.md) documents the GitHub Actions backend and frontend checks used for review. It does not deploy the application or make external AI requests.
