# Official submission requirements and owner checklist

This checklist reflects the requirements confirmed by the official submission form. Repository and release URLs below are verified public URLs; submission metadata remains owner-controlled until the form is submitted. The owner confirms the original repository is private; authenticated repository metadata verified that state on 5 December 2026. Earlier public exposure is not claimed erased from copies, forks, or caches.

## Proposed submission metadata

- **Project title:** AgriIntel AI — Evidence-Grounded Agricultural Research Platform
- **Public repository name:** `AgriIntel-AI-Public`
- **Release version:** `v1.0.0`
- **Workshop date:** 27 November 2026
- **Initial project commit:** `0dfbda4496286bc9dcea2a0ee691f212be2285a4`, dated 1 December 2026 (sanitized root commit). This is after the workshop date. The exact challenge-window opening and closing dates were not supplied in the repository, so eligibility against the window **cannot yet be confirmed**; obtain organizer confirmation.

## Requirement status

| Official requirement | Current evidence/status |
|---|---|
| Public GitHub repository | **Verified.** [RIPU05/AgriIntel-AI-Public](https://github.com/RIPU05/AgriIntel-AI-Public) is public with `main` as default branch. The separate original repository `RIPU05/Agriintel-AI` remains owner-confirmed private; prior exposure may remain in other copies. |
| Source code | Present in the public repository and published source release; final submission packaging is still owner-controlled. |
| Commit history | Present in further-sanitized form with authentic surviving commit metadata. See the [sanitization notice](../../docs/publication-sanitization-notice.md); disclose history sanitization and do not imply organizer approval. |
| `AGENTS.md` | Present and tracked in the candidate. |
| Tests | Present in `tests/`; previously validated baseline is 119 backend tests. Do not represent that as a fresh run in this documentation update. |
| Codex Evidence Pack | Present in this directory; it covers lifecycle stages, capabilities, model/effort evidence and caveats. Stage names now match the official terminology in the [lifecycle map](./lifecycle-evidence.md). |
| Live URL **or** runnable release with clear setup | **Verified runnable release.** The local synthetic release and setup instructions are documented in the [demo guide](../../docs/competition-demo.md); published [v1.0.0](https://github.com/RIPU05/AgriIntel-AI-Public/releases/tag/v1.0.0) includes `AgriIntel-AI-Public-v1.0.0-source.zip`. No hosted URL is claimed. |
| New, individual project, started within challenge window | Individual authorship/new-project status are not independently proven by these files. Initial commit is 1 December 2026, after the 27 November workshop; exact challenge window dates require organizer confirmation. |
| Public accessibility and no confidential employer code, customer data or credentials | Public repository accessibility is verified. Uncleared source-derived material and private work-sample/application documents are excluded; credentials, customer records, and private databases are not part of the candidate. Earlier public exposure cannot be erased by this local work. |

## Optional, not required

The form describes GitHub Actions, scheduled tasks, skills and `@codex` pull-request reviews as welcome additions, not mandatory. None should be implemented solely to satisfy optional requirements. No mandatory open-source license or live application OpenAI API integration is stated. Do not add a project license without owner selection; existing AI behavior and limitations remain accurately described in the pack.

## Outstanding owner actions before submission

- [ ] Confirm the exact challenge-window dates and eligibility with the organizer.
- [ ] Keep the owner-confirmed private original repository private. Do not claim that historical public exposure was erased from all copies.
- [ ] Maintain the owner-selected exclusion of uncleared source-derived materials; retain only rights status, public citations, methodology, engineering evidence, and synthetic data.
- [ ] Preserve the image provenance and ChatGPT-generated disclosure; applicable terms and visual review are recorded in [image provenance](../../frontend/public/images/IMAGE-PROVENANCE.md).
- [ ] Obtain organizer acceptance of sanitized history; do not imply that acceptance already exists.
- [x] Public repository and `v1.0.0` source release exist; remote URLs and assets were verified in Phase 19A. No competition submission has occurred.
- [ ] Before submission, recheck that the public repository contains the required source, commit history, `AGENTS.md`, tests and evidence pack, and verify the selected runnable-release instructions from a clean clone. If a live URL is selected instead, separately clear deployment security and source rights.
- [ ] Assemble the submission form with the confirmed title/name/version and only real published URLs. Do not submit proposed URLs as if they existed.

## Final evidence checks

From the repository root, verify each cited hash with `git cat-file -e <hash>^{commit}` and recheck relative links in the pack. Do not stage ignored `data/local/`, `imports/`, `exports/`, `private-research/`, private screenshots, secrets or unreviewed design changes. Tests and a local runnable demo do not themselves establish public rights or public shipment.
