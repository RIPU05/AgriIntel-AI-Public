# Continuous validation

The public repository uses `.github/workflows/ci.yml` as a reproducible,
read-only validation workflow. It runs for pull requests targeting `main`, pushes
to `main`, and manual `workflow_dispatch` requests.

## Checks

Two bounded Windows jobs run independently:

- **Backend validation** uses Python 3.12, installs the committed Windows x64
  lock and test extra, runs `pip check`, executes the complete pytest suite,
  and creates the documented synthetic demonstration. The fixture generator
  verifies fictional source provenance and the workflow asserts exactly 268
  records plus the synthetic-data label.
- **Frontend validation** uses Node.js 20, installs `frontend/package-lock.json`
  with `npm ci --ignore-scripts`, then runs the existing `typecheck`, `lint`,
  and production `build` scripts.

The Windows runner is intentional: `requirements-py312-lock.txt` is resolved
for CPython 3.12.10 on Windows x64 and is not silently treated as portable to
other operating systems. The workflow uses the project's existing commands;
it does not add product features, test data, or dependencies.

## Security boundaries

The workflow grants only `contents: read`, does not use `pull_request_target`,
does not expose secrets, and makes no deployment, database, paid AI, or
external-model request. `AGRIINTEL_AI_ENABLED=false` makes the backend job's
no-live-AI boundary explicit. The generated SQLite fixture is ignored local
data and is not published as an artifact. Official actions are pinned to full
commit SHAs and each job has a 20-minute timeout.

## Interpreting failures and running locally

A backend failure is reported separately from a frontend failure. Start with
the first failing command and its log; do not weaken tests or replace the
locked dependencies to obtain a green run. A fixture failure means either its
reviewed counts/provenance changed or the generator could not safely create a
new ignored target.

From a clean repository checkout, the equivalent checks are:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-py312-lock.txt
.\.venv\Scripts\python.exe -m pip install --no-deps --no-build-isolation -e ".[test]"
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe scripts/create_synthetic_demo.py
cd frontend
npm.cmd ci --ignore-scripts
npm.cmd run typecheck
npm.cmd run lint
npm.cmd run build
```

Automation makes these existing release checks repeatable for every proposed
change and reports failures for review. This workflow does not configure
repository branch protection or required checks; repository administrators
must enable those rules separately if CI is to be a merge requirement. A
successful local run is not by itself evidence of a remote run. Phase 19A
verified these public runs for the merged workflow:

- [Pull request run 47565697152](https://github.com/RIPU05/AgriIntel-AI-Public/actions/runs/47565697152) — success.
- [Pull request synchronization run 47566313691](https://github.com/RIPU05/AgriIntel-AI-Public/actions/runs/47566313691) — success.
- [Merged-main run 47567585626](https://github.com/RIPU05/AgriIntel-AI-Public/actions/runs/47567585626) — success.
