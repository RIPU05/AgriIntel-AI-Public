# Official submission requirements and owner checklist

This checklist reflects the requirements confirmed by the official submission form. Proposed metadata is planning only; proposed repository/release URLs do not exist yet and are not presented as links.

## Proposed submission metadata

- **Project title:** AgriIntel AI — Evidence-Grounded Agricultural Research Platform
- **Public repository name:** `AgriIntel-AI-Public`
- **Release version:** `v1.0.0`
- **Workshop date:** 27 November 2026
- **Initial project commit:** `473c85ade292623080db3190adacca2a5eb0dd02`, dated 1 December 2026 (`git log --reverse` in this sanitized candidate). This is after the workshop date. The exact challenge-window opening and closing dates were not supplied in the repository, so eligibility against the window **cannot yet be confirmed**; obtain organizer confirmation.

## Requirement status

| Official requirement | Current evidence/status |
|---|---|
| Public GitHub repository | **Pending.** Proposed name is above; no repository URL is claimed to exist. Existing public-remote exposure and rights blockers must be resolved before publication. |
| Source code | Present in this local candidate; publication is pending. |
| Commit history | Present in sanitized form. See the [sanitization notice](../../docs/publication-sanitization-notice.md); disclose history sanitization and obtain organizer acceptance. |
| `AGENTS.md` | Present and tracked in the candidate. |
| Tests | Present in `tests/`; previously validated baseline is 119 backend tests. Do not represent that as a fresh run in this documentation update. |
| Codex Evidence Pack | Present in this directory; it covers lifecycle stages, capabilities, model/effort evidence and caveats. Stage names now match the official terminology in the [lifecycle map](./lifecycle-evidence.md). |
| Live URL **or** runnable release with clear setup | The local synthetic runnable release and setup instructions are documented in the [demo guide](../../docs/competition-demo.md). No live URL is claimed; public shipment remains incomplete. |
| New, individual project, started within challenge window | Individual authorship/new-project status are not independently proven by these files. Initial commit is 1 December 2026, after the 27 November workshop; exact challenge window dates require organizer confirmation. |
| Public accessibility and no confidential employer code, customer data or credentials | Not yet established for a public release. Sanitization/privacy/source-rights review and remote exposure remain outstanding; credentials/private research data are excluded from this candidate by the existing documented boundary. |

## Optional, not required

The form describes GitHub Actions, scheduled tasks, skills and `@codex` pull-request reviews as welcome additions, not mandatory. None should be implemented solely to satisfy optional requirements. No mandatory open-source license or live application OpenAI API integration is stated. Do not add a project license without owner selection; existing AI behavior and limitations remain accurately described in the pack.

## Outstanding owner actions before submission

- [ ] Confirm the exact challenge-window dates and eligibility with the organizer.
- [ ] Resolve existing public-remote exposure and outstanding source-rights, privacy, image-rights and dependency-attribution decisions documented in the [sanitization notice](../../docs/publication-sanitization-notice.md) and [source-rights register](../../docs/source-rights-register.md).
- [ ] Obtain organizer acceptance of sanitized history; do not imply that acceptance already exists.
- [ ] Decide whether and how to create the public repository and `v1.0.0` release after clearance. No push, visibility change, release, or submission has occurred.
- [ ] Before submission, ensure the public repository contains the required source, commit history, `AGENTS.md`, tests and evidence pack, and verify that the selected runnable-release instructions work from a clean clone. If a live URL is selected instead, separately clear deployment security and source rights.
- [ ] Assemble the submission form with the confirmed title/name/version and only real published URLs. Do not submit proposed URLs as if they existed.

## Final evidence checks

From the repository root, verify each cited hash with `git cat-file -e <hash>^{commit}` and recheck relative links in the pack. Do not stage ignored `data/local/`, `imports/`, `exports/`, `private-research/`, private screenshots, secrets or unreviewed design changes. Tests and a local runnable demo do not themselves establish public rights or public shipment.
