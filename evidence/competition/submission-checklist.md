# Submission and public-safety checklist

## Completed locally — not yet published

- [x] Tracked [AGENTS.md](../../AGENTS.md), [README](../../README.md), chronological [development log](../../docs/development-log.md) and [lifecycle tracker](../lifecycle-tracker.md).
- [x] Public-safe, source-linked evidence summaries in this directory; verified local commit references and relative Markdown links at Milestone 16.
- [x] [Fictional runnable release](../../docs/competition-demo.md) with 268 verified observations, clean-copy startup/browser check, test-copy review/export evidence, full backend and frontend quality gates.
- [x] Genuine database kept read-only and out of Git; source-use and AI restrictions documented in [release readiness](../../docs/release-readiness.md).

## Owner decisions / work still pending

- [ ] Confirm official challenge deadline, rubric and exact lifecycle-stage terminology from organizer material; the eight labels here remain provisional.
- [ ] Review the separate [publication-copy sanitization notice](../../docs/publication-sanitization-notice.md). This local copy's history was sanitized, but the public remote still exposes restricted historical commits. No remote history rewrite, push, deployment, or submission has occurred. Confirm source rights, licenses, privacy, and the organizer's history requirements before any publication decision.
- [ ] Privacy-review the owner-provided Milestone 16 screenshot before attaching any public copy to the [model and reasoning log](./model-reasoning-log.md). Earlier milestones still need their own verified UI/export evidence; do not infer their settings from Milestone 16.
- [ ] Review and approve any screenshot or short demo recording; integrated-browser full-page captures previously cropped content. Exclude credentials and private documents.
- [ ] Assemble the final Codex Evidence Pack submission wrapper, using this index and only approved artifacts; do not upload raw conversations or private session logs.
- [ ] Decide on the **runnable local synthetic release** versus a live URL. Public deployment needs separate HTTPS/security and source-rights decisions; genuine publication is currently **NO-GO**.
- [ ] Obtain explicit owner and organizer approval for any use of rewritten history; organizer approval is not currently established.
- [ ] After authorization, publish the GitHub repository with commit history and verify a clean clone can follow the [demo guide](../../docs/competition-demo.md). Then submit the required links by the organizer-confirmed date.

## Final validation before any publication

From the repository root, verify hashes/references with `git cat-file -e <hash>^{commit}` and run the link audit recorded in the [development log](../../docs/development-log.md). Review `git status --short` and `git diff --cached --name-only`; stage only approved evidence. Do **not** stage ignored `data/local/`, `imports/`, `exports/`, `private-research/`, private screenshots, secrets or unreviewed design changes. A successful local test does not grant source redistribution permission or establish live LLM quality.
