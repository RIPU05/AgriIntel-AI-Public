# Benchmark and engineering-usability evidence summary

This summary consolidates the completed automated benchmark and the internal Phase 18F assessment. It excludes raw benchmark files, credentials, and machine-specific paths; raw artifacts remain outside Git.

## Phase 18E.4 automated benchmark

- **Python/CSV condition:** accuracy **100/100**; traceability **20/20**. Three five-task batch trials were recorded; median batch execution was **0.0046335 seconds**.
- **Deterministic Ask-only condition:** accuracy **50.2/100**; traceability **16/20**. The exact five questions rendered successfully in **15/15** trials. This execution success is separate from answer accuracy: bounded responses omitted or deferred some requested components and required follow-up evidence navigation.
- These are automated engineering measurements, not human timings, user feedback, or productivity claims.

## Phase 18E.5 and 18F status

Phase 18E.5 is **closed incomplete**. The supplemental full-workflow benchmark did not complete because the authenticated browser session expired; no full-workflow score or timing is claimed. Phase 18F is complete as an **internal engineering usability assessment**, not independent user testing. Verified observations include synthetic disclosures, filters, raw/normalized values, review states, evidence locators, deterministic offline Ask behavior, and the need for follow-up navigation on compound questions. No participant sessions, accessibility study, or user feedback were conducted.

## Interpretation boundary

The results do not establish human productivity, general agricultural accuracy, live model quality, or superiority of either approach. The CSV baseline is task-specific and was generated from the same fictional records; the application condition measured exact-question UI rendering and bounded evidence output.
