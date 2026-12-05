# Research methodology

## Claim lifecycle

discovered -> extracted -> normalized -> cross_checked -> human_verified

Alternative outcomes are needs_review, rejected, and superseded.

## Evidence requirements

Each factual claim should retain the original URL or uploaded-file identifier, publisher, title, publication date when available, retrieval date, page/table/row/section, excerpt or extraction location, raw value, normalized value, unit, reference period, and reviewer decision.

## Rules

- An LLM may suggest candidates or extract text, but its assertion is not evidence or verification.
- Preserve null, not reported, and zero separately.
- Preserve source conflicts and explain comparability decisions.
- Never infer absence from a source that simply omits a field.
- Retain raw text and raw values before normalization.
- Use only permitted public sources, official downloads, APIs, or uploaded material.

## Review checklist

1. Is the source original or a clearly identified official reproduction?
2. Does the evidence support the exact claim, geography, unit, and time period?
3. Are names and entities disambiguated without unsupported merging?
4. Are conflicting sources preserved?
5. Has a human reviewer inspected the evidence before verification?

The implemented local review state machine, correction policy, duplicate safeguards and event fields are specified in [verification workflow](./verification-workflow.md). New authenticated review decisions derive operator identity from the server session; historical self-reported entries remain unchanged. A human review decision never changes the original raw row or source identity.
