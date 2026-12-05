# Minimal local operator security — Milestone 13

The public website and `/health` remain public. All `/api/v1/` research and workflow routes require an authorized operator by default; there is **no publicly distributable genuine research dataset** yet. The Next.js `/workspace` proxy redirects unauthenticated browser navigation to `/login`, but FastAPI enforces the actual boundary on direct API calls. The public site does not offer account registration or a synthetic-mode switch.

## Configuration and session

- Privately set `AGRIINTEL_OPERATOR_ID` and `AGRIINTEL_OPERATOR_PASSWORD_HASH`; neither has a default. The hash is Argon2id via `argon2-cffi`. Generate one locally with an interactive, non-logging command such as `python -c "from getpass import getpass; from argon2 import PasswordHasher; print(PasswordHasher().hash(getpass()))"`, then place only the hash in a private server-side environment. Never put credentials or hashes in `NEXT_PUBLIC_` variables or Git.
- Login uses a generic error. Five failed attempts from one client address within 15 minutes temporarily block further attempts. This is in-process local-MVP throttling, not distributed abuse protection.
- A successful login issues a 256-bit opaque random token in an HttpOnly, SameSite=Strict cookie. Only a SHA-256 digest of the token is held in server memory. Sessions expire after 30 minutes, are invalidated at logout, and are lost on server restart. No authentication table or genuine-research-database change is created.
- The cookie is Secure on HTTPS or with `AGRIINTEL_COOKIE_SECURE=1`; loopback HTTP development may use `0`. HTTPS, Secure cookies, trusted reverse-proxy headers and stronger distributed rate limiting are mandatory before deployment.
- Cookie-authenticated POST operations require a session-specific `X-CSRF-Token`; the Next.js server obtains it through the authenticated `/api/v1/auth/session` endpoint. Same-origin checks remain in existing frontend action/proxy routes.

## Backend-protected endpoint inventory

- Read-only but restricted: FPO records, evidence, history, statistics, source registry/catalogue, import history, crop/market/infrastructure readiness and observations, review queue/readiness, report summary/readiness, AI/research readiness and deterministic queries. Authentication alone does not authorize public redistribution.
- Existing operational workflows: `POST /api/v1/extraction/preview`, `POST /api/v1/imports`, `POST /api/v1/records/{id}/review`, `POST /api/v1/reports/export`, and `POST /api/v1/ai/evidence-analysis`. All require authentication and CSRF, then retain their independent loopback, test-copy, source-use, mode, fingerprint, export and external-processing gates. No operator can use authentication to migrate or activate the genuine database.
- `POST /api/v1/auth/login` is the sole unauthenticated API action. `GET /api/v1/auth/session` requires the session cookie; `POST /api/v1/auth/logout` additionally requires CSRF. `/health` returns only an availability flag.

Authenticated review decisions record the operator ID from the server session, ignoring any client-provided reviewer name. Historical self-reported review records remain unchanged. Normal API startup now uses an existing-file SQLite read-only URI, verifies `PRAGMA query_only=ON` and skips startup DDL when `AGRIINTEL_DATABASE_READ_ONLY=1` (the default for an unspecified application URL). The ignored Milestone 12E helper is no longer required and is **not** production authentication or a deployment security control.

## Remaining requirements

Source rights and external-processing permission are unresolved. Genuine crop, market and infrastructure schemas remain absent; import, review-write, restricted export and external-AI gates remain off in ordinary mode. Multi-process deployment would require a shared session/revocation and rate-limit store, TLS, reverse-proxy hardening, access logging without secrets, secret rotation and a formal security review. No deployment is authorized in this milestone.
