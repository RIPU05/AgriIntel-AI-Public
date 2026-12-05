# Reproducible synthetic competition demonstration

**SYNTHETIC DEMONSTRATION DATA.** This runnable local release uses entirely fictional organizations, observations and source identities. It is not a copy of the genuine database, a public agricultural dataset or a live OpenAI model evaluation. Product feature scope is frozen.

## Clean setup (Windows PowerShell)

Use Python 3.12 and Node.js 20.9 or newer. In a clean checkout containing the committed repository files, from the repository root:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-py312-lock.txt
.\.venv\Scripts\python.exe -m pip install --no-deps --no-build-isolation -e ".[test]"
cd frontend
npm.cmd ci --ignore-scripts
npm.cmd run build
cd ..
.\.venv\Scripts\python.exe scripts/create_synthetic_demo.py
```

The final command creates only ignored `data/local/agriintel-competition-demo.sqlite3`, refuses any existing target or symlink and verifies its source metadata and record counts. No government PDF, private workbook, genuine database, ignored preview helper or external API key is required. If the command reports that the target exists, inspect it separately; it will **not** overwrite it. Repeated runs produce the same reviewed observations and source identities, but SQLite file bytes/timestamps are not claimed bit-for-bit reproducible.

Milestone 15 clean-copy verification used a local Git clone with no ignored database, private-research directory, virtual environment or Node modules. A fresh Python 3.12 virtual environment installed the project and test extras; `npm ci --ignore-scripts` installed 365 packages from the lockfile and reported 0 vulnerabilities; the production frontend build passed. The fixture command produced the counts below, then refused a repeat invocation without changing its file hash. The clean-copy backend started on loopback with read-only mode, accepted a fictional operator login, returned `401` for an unauthenticated research request and returned a `deterministic_offline` crop/market research response with valid evidence links. The clean-copy frontend login, query, evidence navigation and logout worked; both clean-copy servers were stopped. Its full backend suite passed 118 tests with one FastAPI/OpenTelemetry dependency deprecation warning. This clean-copy test used the then-current bounded Python dependency resolution, not a byte-for-byte lock of future installations.

| Fictional observation family | Verified rows |
|---|---:|
| FPO | 1 |
| Crop | 16 |
| Historical market arrivals | 238 |
| Warehouse directory | 4 |
| Historical cold-storage statistics | 6 |
| Infrastructure projects | 3 |
| **Total** | **268** |

## Private operator setup and startup

Choose a private demo password; do not print it or write it to a tracked file. In the backend terminal, from the repository root, set the following session-only environment variables. The interactive hash command captures output into the environment variable without printing the password:

```powershell
$env:AGRIINTEL_DATABASE_URL='sqlite:///data/local/agriintel-competition-demo.sqlite3'
$env:AGRIINTEL_DATABASE_READ_ONLY='1'
$env:AGRIINTEL_OPERATOR_ID='fictional-demo-operator'
$env:AGRIINTEL_OPERATOR_PASSWORD_HASH=(& .\.venv\Scripts\python.exe -c "from getpass import getpass; from argon2 import PasswordHasher; print(PasswordHasher().hash(getpass()))")
$env:AGRIINTEL_REVIEW_MODE='read_only'
$env:AGRIINTEL_INGESTION_MODE='read_only'
$env:AGRIINTEL_EXPORT_MODE='read_only'
$env:AGRIINTEL_AI_ENABLED='false'
$env:AGRIINTEL_COOKIE_SECURE='0' # loopback HTTP only
.\.venv\Scripts\python.exe -m uvicorn agriintel.api:app --app-dir backend --host 127.0.0.1 --port 8000 --workers 1 --no-access-log
```

In a second terminal:

```powershell
cd frontend
$env:AGRIINTEL_API_BASE_URL='http://127.0.0.1:8000'
npm.cmd run start -- --hostname 127.0.0.1 --port 3000
```

Open `http://127.0.0.1:3000/login`. Both processes must bind to loopback. Stop each with **Ctrl+C**; in-memory sessions then expire with the backend process. Clear the temporary operator environment variables after shutdown. Do not turn off read-only mode on the demonstration database. The app has no default account, public write switch or unrestricted synthetic-mode switch.

## Ten-minute existing-feature walkthrough

1. Sign in with the privately chosen fictional operator credential. Show public pages are open, while direct research API access without a session is denied.
2. Navigate to FPO Explore and open the one fictional historical record and its evidence. The **SYNTHETIC DEMONSTRATION DATA** label remains visible.
3. Open Crop Intelligence: inspect source period/unit, literal zero and an unresolved value, then follow an evidence link.
4. Open Market Intelligence: explain annual historical arrivals are **not** current prices; filter a commodity/district, move to the next populated page and return from evidence.
5. Open Infrastructure Intelligence's three existing sections: directory leads, historical cold-storage statistics and projects. Do not call a directory entry operational or a completed project an operating facility.
6. Ask AgriIntel a bounded question about available crop or market observations. Identify `deterministic_offline` response mode and open a cited existing evidence route. An unavailable or unsupported question abstains. This is **not** a live OpenAI response or proof of LLM quality.
7. Open Sources → Prepare document. Explain the preview-only candidate workflow; the normal demo has no fictional registered upload adapter, so do **not** submit a genuine PDF. The focused synthetic preview test below demonstrates the existing positive path without persistence.
8. Open Review and Reports. Normal demo write/export controls stay disabled by the read-only/test-copy gates. The focused isolated tests below demonstrate authenticated review identity and a permitted fictional CSV export; do not weaken the normal demo gate to show buttons.
9. Show the operator can log out and no longer access the research workspace.

The following tests run positive document-preparation, review and permitted-export workflows only on independent temporary fictional test databases. They are **test evidence**, not operations performed in the normal read-only browser demo:

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests/test_document_preview.py::test_operator_document_preview_remains_non_persistent tests/test_operator_auth.py::test_review_identity_cannot_be_spoofed tests/test_operator_auth.py::test_permitted_synthetic_export_requires_operator_and_csrf
```

That exact focused command passed **3 tests** in Milestone 15. The full original-workspace backend suite passed **119 tests**; TypeScript, ESLint and the production build passed. No genuine source bytes or API key were supplied to those checks.

## Source authorization and competition boundary

Genuine source-derived records, extracted tables, restricted excerpts, unapproved derived datasets, and personal contacts are excluded from this runnable source release. Government publication is not treated as a reuse grant. No source is approved for external AI processing. The [source-rights register](./source-rights-register.md) records source identity, public citations, rights status, and the exclusion decision. This demonstration does not migrate, import, export or publish genuine data.

## Competition evidence to preserve later

Retain actual terminal output showing fixture counts, clean setup, backend/frontend startup, protected-route denial, successful fictional login, deterministic query mode, evidence navigation, test-copy review/export checks and passing validation. The tracked [development log](./development-log.md), [lifecycle tracker](../evidence/lifecycle-tracker.md) and [AGENTS.md](../AGENTS.md) show the development lifecycle. Record model/reasoning settings only if observable; do not infer historic settings. The full Codex Evidence Pack, public GitHub push and any live URL/submission are **not** part of this milestone.

Known limitations: sessions and throttling are single-process; browser screenshot cropping remains unreliable; public hosting needs HTTPS, reverse-proxy/host changes and a fresh security review; and live model quality is unestablished. Python dependency pins are recorded in [requirements-py312-lock.txt](../requirements-py312-lock.txt) for CPython 3.12.10 on Windows x64; re-resolve for other platforms. The runnable synthetic local release does not contain genuine research data.
