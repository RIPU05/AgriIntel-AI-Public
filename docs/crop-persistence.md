# Crop statistics persistence (Milestone 12C.2)

## Schema boundary

The [CropStatistic model](../backend/agriintel/models.py) stores one source-backed crop claim per cell. It preserves the original and conservative normalized district/crop labels, season, statistical measure, reference period, raw numeric text, parsed numeric value, both unit labels, physical/printed pages, table/row/column locators, row type, quality issues, review status and claim hash. A unique `(source_id, claim_sha256)` constraint makes exact replays idempotent while retaining differing claims.

The crop table is intentionally excluded from normal [database initialization](../backend/agriintel/database.py). Existing startup paths therefore do not mutate the genuine legacy database by creating a new crop table. The adapter remains in-memory until the explicit migration and persistence gates are approved.

## Explicit migration

Run only against an approved local SQLite copy or an explicitly approved target:

```powershell
.\.venv\Scripts\python.exe -m agriintel.crop_migration --database C:\path\to\approved-copy.sqlite3
```

The migration creates a timestamped `.pre-crop-*.sqlite3` backup before creating `crop_statistics`. It is SQLite-only, does not import source data, and is not called by API startup. The genuine database was not migrated during Milestone 12C.2.

## Guarded persistence

[persist_crop_extraction](../backend/agriintel/crop_persistence.py) requires all of the following:

1. `authorize_persistence=True`;
2. `authorize_source_use=True`;
3. the crop schema already installed by the explicit migration;
4. a non-empty, fingerprinted extraction with consistent candidate provenance.

The function performs no downloads, OCR, normalization corrections, human verification, or automatic review approval. Unresolved values become `needs_review`; numeric candidates remain `extracted`. Persistence is atomic and exact replays return the existing import run.

The authorization booleans are application-call gates, not an identity or billing control. A future production workflow still requires authenticated ownership, source-rights confirmation, review policy and a protected deployment context.

## Validation

Synthetic temporary SQLite tests verify startup non-creation, backup-before-migration, authorization failures, successful insertion and idempotent replay. No genuine agricultural records are used by these tests and no genuine database write was performed.
