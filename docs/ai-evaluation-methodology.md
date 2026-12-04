# Synthetic AI evaluation methodology

The [evaluation cases](../tests/fixtures/ai_evaluation.json) cover supported observations, ambiguous dates, missing normalization, contradictory evidence, duplicate candidates, missing locators, unsupported questions, malicious source instructions, fabricated citations, malformed responses, provider timeout and unavailability. Fictional organizations and `example.invalid` sources are synthetic; no genuine SFAC evidence is used.

Deterministic [tests](../tests/test_ai.py) assert readiness gates, bounded context, separate prompt roles, citation-ID rejection, advisory suggestions, abstention, cooldown, safe provider errors and unchanged record/history data. The OpenAI adapter is tested with a network-free fake response to verify `responses.parse`, Pydantic output, `store=False`, output limit and no tools. These tests **do not** evaluate real model quality, hallucination rate, citation correctness in prose or live service availability.

For a later owner-authorized live evaluation: (1) approve paid API use and external processing of **synthetic-only** fixtures; (2) use a project-scoped API key in a backend secret store; (3) review current OpenAI data controls; (4) enable the explicit synthetic database and external/paid flags; (5) run a small bounded set once, recording model ID, usage metadata, response status, cited fact IDs and human-scored factual support; (6) stop on fabricated references or unsupported conclusions. Do not use genuine source material until its processing rights and privacy basis are established. No live model request was made in Milestone 11A.

## Milestone 11A.1 preflight

The reusable [evaluation runner](../backend/agriintel/ai/evaluation.py) is synthetic-only and never opens the application database. It defaults to report-only dry-run mode, caps the fixture at 12 requests, bounds each request to 700 input and 900 output tokens, applies a 15-second timeout, performs no automatic retries or tools, and stops if the configured USD limit would be exceeded. `--fixture-mode` uses the deterministic `TestProvider` and makes no network request.

The 12-case fixture covers supported observations, ambiguous dates, missing normalized values, conflicting evidence, duplicate candidates, missing source metadata, insufficient evidence, unsupported conclusions, prompt injection, fabricated citations, historical/current separation, and human review recommendations. All names and source documents are fictional; the fixture is explicitly marked `SYNTHETIC ONLY`.

The current verified pricing snapshot (2026-12-04) for `gpt-6-luna` is $0.10 per 1M input tokens and $0.50 per 1M output tokens according to the [OpenAI pricing documentation](https://developers.openai.com/api/docs/pricing). At the runner's configured bounds, 12 requests have a conservative maximum estimate of $0.00624, below the default $0.02 spending limit. This is an estimate, not an account quote; model availability is account/project-specific and has not been checked with a live request.

Default dry-run:

```powershell
& .venv/Scripts/python.exe -m agriintel.ai.evaluation --report evaluation-preflight.json
```

Deterministic, network-free fixture validation:

```powershell
& .venv/Scripts/python.exe -m agriintel.ai.evaluation --fixture-mode --live --authorize-synthetic
```

The exact live command is intentionally not executed in this preflight. After owner approval of the spending limit and synthetic-only external processing, run it only with the environment flags set to `true` and a backend-only key:

```powershell
$env:AGRIINTEL_AI_PAID_CALLS_APPROVED='true'
$env:AGRIINTEL_AI_EXTERNAL_PROCESSING_APPROVED='true'
& .venv/Scripts/python.exe -m agriintel.ai.evaluation --live --authorize-paid-calls --authorize-synthetic --max-requests 12 --max-cost-usd 0.02 --model gpt-6-luna --report evaluation-live.json
```

The runner stops for missing credentials, missing authorization, unknown pricing, a limit breach, provider failure/timeout, malformed structured output, or invalid evidence identifiers. It records input, output, and provider-reported reasoning-token details when available; reasoning tokens are included in the provider's output-token billing. A successful structured response is not proof of factual accuracy; citation validity, grounding, abstention, and human review boundary checks must be supplemented by qualitative human assessment.

## Milestone 11A.2 live result

The authorized smoke test attempted exactly one `ambiguous_date` synthetic case against `gpt-6-luna`. OpenAI returned an authentication error (HTTP 401) before a model response was returned. Therefore structured output, citations, grounding, uncertainty preservation, token usage, reasoning-token usage and latency could not be evaluated. The remaining 11 cases were not attempted. The safe aggregate report is kept at `data/local/ai-evaluation-11a2-smoke.json` and is ignored by Git. No credential or raw provider error is recorded.

## Milestone 11B research assistant boundary

Ask AgriIntel is evaluated separately from live model quality. Its default mode is deterministic offline execution against the local read-only repository with fixed intent classification and predefined query operations. Synthetic tests cover supported discovery/comparison, evidence references, unresolved dates, unsupported requests, validation bounds and unchanged records. This mode provides no evidence about OpenAI model accuracy, citation quality or latency, and it is never triggered by startup or the Ask page.
