# Codex model and reasoning-effort evidence

## Confirmed versus unconfirmed

| Category | Evidence | Responsible statement |
|---|---|---|
| Confirmed historical Codex model IDs | None in tracked development records | **Unrecoverable from this repository.** Do not infer a model from commit dates or code quality. |
| Confirmed historical reasoning-effort settings, changes, token/context usage or cost | None in tracked records; [AGENTS.md](../../AGENTS.md) requires observable settings only | **Unrecoverable.** Earlier [lifecycle entries](../lifecycle-tracker.md) explicitly mark settings unobserved. |
| Current Milestone 16 session | Available session metadata reported working directory/status/Git context, but no model ID or effort field | No exact Codex model/effort claim is made. A non-exportable runtime description is not a verified selector record. |
| Owner-reported Codex settings | None supplied in the tracked repository | No historical setting is attributed to the owner. |
| AgriIntel application API model | [AI architecture](../../docs/ai-intelligence-architecture.md) and [evaluation methodology](../../docs/ai-evaluation-methodology.md) document configurable `gpt-6-luna` | This is the **application provider model**, not the Codex model used to build the repository. |
| Live application model result | [11A.2 methodology result](../../docs/ai-evaluation-methodology.md#milestone-11a2-live-result), commit `17c6c1f` | One synthetic smoke attempt returned HTTP 401 before model output; no grounding, usage, cost or quality result was established. |

## Owner-completable selection log — no historical rows invented

Only add a row after inspecting a real Codex UI/export that displays the setting. Store a privacy-reviewed screenshot or official export separately; do not publish raw sessions, keys or private prompts.

| Date/session (sanitized) | Stage and task | Exact Codex model shown | Reasoning effort shown | Why selected (owner-confirmed) | Evidence location and reviewer |
|---|---|---|---|---|---|
| _Owner to verify_ | _e.g., source-rights audit_ | _Not yet verified_ | _Not yet verified_ | _Do not backfill from memory as fact_ | _Approved capture only_ |

**Prospective discipline, not historical evidence:** prefer greater reasoning effort for source rights, security boundaries and conflicting claims; use proportionate effort for bounded implementation and regression tests; use lighter effort for mechanical link checks. Record the actual available model/effort, rationale and any change **at the time of future work**. Do not present this recommendation as a setting used in earlier milestones.
