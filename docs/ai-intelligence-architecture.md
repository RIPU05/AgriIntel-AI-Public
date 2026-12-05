# Evidence Intelligence — Milestone 11A

This is an advisory, **synthetic-only** analysis slice. The genuine SFAC source's external-processing permission is unresolved. A copied genuine database is still restricted. No AI result writes a record, changes a normalized field, creates a review event or grants human verification.

## Boundaries

- [AI service](../backend/agriintel/ai/service.py) reads configuration and applies a 30-second per-record in-process cooldown. Default: disabled. A loopback client, explicit `AGRIINTEL_AI_ENABLED=true`, a configured provider/model and an `agriintel-ai-synthetic-*.sqlite3` database with `AGRIINTEL_AI_SYNTHETIC_DB=1` are required. The source ID must also begin `synthetic_ai_`. These checks prevent accidental use of a renamed genuine database copy with unchanged source IDs; they are not proof of rights or a security boundary against a privileged local operator.
- `GET /api/v1/ai/readiness` reports configuration readiness, **not** a successful live provider check. `POST /api/v1/ai/evidence-analysis` accepts a record ID and a question of at most 200 characters. It retrieves the row server-side; no URL, file path, SQL or provider tools are accepted. The [Next route](../frontend/src/app/(workspace)/workspace/explore/fpos/%5BrecordId%5D/analysis/route.ts) also requires a local same-origin request.
- [Evidence construction](../backend/agriintel/ai/evidence.py) sends only bounded synthetic facts: source identity/period, locator, raw and normalized names/dates, district, review status, duplicate flag and at most 900 characters of synthetic excerpt. The prompt separates governing instructions from JSON-encoded **untrusted** evidence. Input is bounded to 2,200 fact-value characters; output to 900 model tokens. No automatic analysis occurs on page load.
- [Structured output](../backend/agriintel/ai/schemas.py) distinguishes source observations, interpretations, unresolved questions and advisory normalized-value suggestions. [Validation](../backend/agriintel/ai/validation.py) rejects missing or fabricated fact identifiers and suggestions in abstained output. Schema and identifier checks cannot prove the factual truth of a cited statement; a researcher must inspect the source and use the separate review workflow.

## Provider and data controls

The [provider adapter](../backend/agriintel/ai/provider.py) uses the official OpenAI Python SDK **3.60.0** with the Responses API, Pydantic Structured Outputs, a 15-second timeout, zero automatic retries, `store=False`, no model tools and configurable model `AGRIINTEL_AI_MODEL` (default `gpt-6-luna`). [OpenAI model documentation](https://developers.openai.com/api/docs/models/gpt-6-luna) lists Luna as a cost-efficient current model with Structured Outputs; the [Structured Outputs guide](https://developers.openai.com/api/docs/guides/structured-outputs?api-mode=responses) documents `responses.parse(..., text_format=...)`. The SDK version and call parameters were checked locally without making a model request.

OpenAI mode additionally requires `AGRIINTEL_AI_EXTERNAL_PROCESSING_APPROVED=true`, `AGRIINTEL_AI_PAID_CALLS_APPROVED=true` and a backend-only `OPENAI_API_KEY`. **No paid call was authorized or executed in 11A or 11A.1.** The [Milestone 11A.1 evaluation runner](../backend/agriintel/ai/evaluation.py) is dry-run by default and adds a second, explicit command-line authorization for live paid calls. The deterministic `test` provider returns explicitly labelled test output; it is not evidence of model reasoning quality.

`store=False` avoids ordinary response application-state storage, but **does not guarantee zero retention**. OpenAI's [data-controls documentation](https://developers.openai.com/api/docs/guides/your-data) describes separate abuse-monitoring retention and account-level Zero Data Retention controls. Assess terms, processing location and organizational settings before any authorized external processing. Never place keys in Next.js or logs, and never send genuine SFAC material without a separate rights/privacy decision.

## Limits

Readiness cannot establish live availability without a provider request. The cooldown is process-local, not distributed. Citation identifiers can be checked mechanically, but semantic grounding, month interpretation, conflict resolution and source rights require human evaluation. The engine is not an autonomous agent, a general chat interface or a verification authority.

## Milestone 11C document-processing extension

The document preparation workbench is separate from the persistent import service. Its readiness
and preview endpoints validate registered-source PDF/CSV/XLSX input, then return temporary
candidates with raw values, normalization, locators, field-level quality issues and deterministic
reconciliation leads. No candidate is inserted, merged, verified or written to the genuine
database. See the [document workflow](document-extraction-workflow.md) and [reconciliation
methodology](record-reconciliation-methodology.md).

The existing provider interface remains the only optional AI extension point. Future interpretation
or reconciliation suggestions must remain bounded, synthetic-fixture tested, visibly model-labelled
and advisory. External AI remains disabled for this milestone; deterministic extraction is never
presented as live model intelligence.

## Ask AgriIntel research assistant — Milestones 11B and 12E

Ask AgriIntel remains a deterministic, read-only query layer. Its API accepts bounded questions plus optional exact district label, FPO-name and limit filters, classifies requests into fixed intents, and executes predefined SQLAlchemy query shapes only. The FPO-name filter applies only to FPO rows. It does not accept arbitrary SQL, URLs, file paths, source excerpts, tools or model instructions.

The existing intents cover record discovery, name search, district comparison, review distribution, unresolved values, source provenance, duplicate/conflict review, evidence inspection, limitations and research gaps. Milestone 12E routes bounded discovery questions to the already implemented FPO, crop production, historical market-arrival, warehouse-directory, historical cold-storage and infrastructure-project tables only when their schemas and rows are present. Each cited result carries a domain, source ID and evidence locator; the frontend opens that domain's existing detail route. Original numeric strings, historical period, geography and review state remain visible. Claims from different domains are never added or converted into cross-domain statistics. Current prices, yields, operational status, shortages, ratios and investment recommendations abstain.

Readiness reports per-domain availability in the current database. A missing or empty table is disclosed rather than searched or populated with a synthetic fallback. The ordinary genuine database therefore supports FPO questions only; synthetic test databases are visibly labelled. The existing report/export workflow remains FPO-only. `/workspace/ask` visibly labels responses **Offline deterministic**; it does not call a model, persist a conversation or change records. The [research architecture](./architecture.md) records the frozen scope and stabilization backlog.
