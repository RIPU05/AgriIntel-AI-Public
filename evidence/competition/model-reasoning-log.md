# Codex model and reasoning-effort evidence

## Confirmed versus unconfirmed

| Category | Evidence | Responsible statement |
|---|---|---|
| Earlier historical Codex model IDs | None in tracked development records | **Unrecoverable from this repository.** The Milestone 16 setting below is not evidence for earlier milestones. |
| Earlier reasoning-effort settings, changes, token/context usage or cost | None in tracked records; [AGENTS.md](../../AGENTS.md) requires observable settings only | **Unrecoverable.** Earlier [lifecycle entries](../lifecycle-tracker.md) explicitly mark settings unobserved. |
| Current Milestone 16 session metadata | Available session metadata reported working directory/status/Git context, but no model ID or effort field | Session metadata alone does not establish a model or effort setting. |
| Owner-reported screenshot confirmation for Milestone 16 | Owner identifies the screenshot as showing **GPT-6-Sol** with **Medium** reasoning effort on 5 December 2026; the record is preserved in commit `6688e77` | Owner-reported evidence for this milestone only. Owner-stated rationale: documentation and evidence reconciliation required careful cross-document consistency but were bounded; they did not require the complexity of security, architecture, or debugging work, so Medium was proportionate. The screenshot remains private and was not independently inspected for publication here. |
| Current evidence-correction task | No selector screenshot or session export confirming this task's exact model/effort is in the repository | **No current-task setting is recorded or inferred.** |
| AgriIntel application API model | [AI architecture](../../docs/ai-intelligence-architecture.md) and [evaluation methodology](../../docs/ai-evaluation-methodology.md) document configurable `gpt-6-luna` | This is the **application provider model**, not the Codex model used to build the repository. |
| Live application model result | Original 11A.2 result commit unavailable after sanitization; [methodology record](../../docs/ai-evaluation-methodology.md#milestone-11a2-live-result) and related surviving commits `65a6dc1` (bounded runner) and `3cab246` (attempt/result record) | One synthetic smoke attempt returned HTTP 401 before model output; no grounding, usage, cost or quality result was established. These related evaluation commits are not Codex development-model evidence and do not replace the unavailable original reference. |

## Selection log — one owner-confirmed milestone, no backfilled history

The owner reports a screenshot of the Milestone 16 selector. Keep the original private until a separate publication privacy review; do not publish raw sessions, keys or private prompts. Earlier rows require their own independent evidence. Commit `6688e77` records the owner report and rationale, not the screenshot itself.

| Date/session (sanitized) | Stage and task | Exact Codex model shown | Reasoning effort shown | Why selected (owner-confirmed) | Evidence location and reviewer |
|---|---|---|---|---|---|
| 5 December 2026 | Milestone 16 — Codex Evidence Pack | GPT-6-Sol | Medium | Owner-reported rationale: documentation and evidence reconciliation were bounded, cross-document tasks, not complex security, architecture, or debugging work. | Owner-provided screenshot; original private, publication review pending. Agent did not inspect or reproduce the screenshot in this turn. |
| _Earlier milestone, if independently verified_ | _Owner to fill_ | _Not yet verified_ | _Not yet verified_ | _Do not backfill from this Milestone 16 row_ | _Approved capture only_ |

**Prospective discipline, not historical evidence:** prefer greater reasoning effort for source rights, security boundaries and conflicting claims; use proportionate effort for bounded implementation and regression tests; use lighter effort for mechanical link checks. Record the actual available model/effort, rationale and any change **at the time of future work**. Do not present this recommendation as a setting used in earlier milestones.

Token usage, reasoning-token usage, and cost are not reported for the 11A.2 attempt because HTTP 401 occurred before any model response. No value is inferred from configured request limits or estimates.
