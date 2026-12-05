# Infrastructure persistence

Persistence is implemented in [infrastructure_persistence.py](../backend/agriintel/infrastructure_persistence.py). It requires both `authorize_persistence=True` and `authorize_source_use=True`, an installed infrastructure schema, SQLite, fictional `synthetic_` source IDs, and synthetic provenance fingerprints. The three acquired official source IDs are rejected until rights are resolved.

Persistence is transactional. Exact claim hashes skip replayed rows; a changed value at the same logical source location is retained as a separate conflicting claim with `needs_review`. Import runs record inserted, skipped, conflicting and rejected counts. Contact names, phones, emails and addresses are not model fields and cannot be returned or persisted.

Migration is explicit and never runs at application startup. The safe synthetic command is:

```powershell
& .venv\Scripts\python.exe -m agriintel.infrastructure_migration --database C:\path\to\synthetic-infrastructure.sqlite3 --authorize-test-use
```

The target must already exist. Migration creates a timestamped SQLite backup, rejects the genuine database fingerprint, refuses partial infrastructure schemas, preserves existing tables and checks foreign keys. It must not be run against `data/local/agriintel.sqlite3`.
