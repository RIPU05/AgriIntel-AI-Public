"""Explicit infrastructure schema migration; never invoked by application startup."""

from __future__ import annotations

import argparse
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from . import models
from .database import infrastructure_schema_installed, make_engine
from .infrastructure.contracts import sha256_file

GENUINE_DATABASE_SHA256 = "21D1E9EE4C4BE4D9AA74B980AE5F098CF04ADD3D7664C2D7655E41C13D7E8CD1"
INFRASTRUCTURE_TABLES = (
    models.InfrastructureImportRun,
    models.InfrastructureWarehouse,
    models.InfrastructureColdStorageStatistic,
    models.InfrastructureProject,
)


def upgrade_infrastructure_schema(engine, *, authorize_test_use: bool = False):
    """Install all infrastructure tables on an explicitly selected synthetic target."""
    if not authorize_test_use:
        raise PermissionError("Infrastructure migration requires explicit test-use authorization")
    if engine.dialect.name != "sqlite":
        raise ValueError("Infrastructure migration supports SQLite only")
    database = engine.url.database
    if not database or database == ":memory:":
        raise ValueError("Infrastructure migration requires an explicit file-backed SQLite target")
    target = Path(database).resolve()
    if not target.is_file():
        raise FileNotFoundError(f"Infrastructure migration target does not exist: {target}")
    if sha256_file(target) == GENUINE_DATABASE_SHA256:
        raise PermissionError("Genuine AgriIntel database is never an infrastructure migration target")
    with engine.connect() as connection:
        existing = {row[0] for row in connection.exec_driver_sql(
            "SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'infrastructure_%'"
        )}
    expected = {model.__tablename__ for model in INFRASTRUCTURE_TABLES}
    if existing and existing != expected:
        raise RuntimeError("Infrastructure schema is partially installed; refusing repair")
    if infrastructure_schema_installed(engine):
        return None
    backup = target.with_name(target.stem + ".pre-infrastructure-" + datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S%f") + target.suffix)
    with sqlite3.connect(target) as original, sqlite3.connect(backup) as saved:
        original.backup(saved)
    try:
        with engine.begin() as connection:
            for model in INFRASTRUCTURE_TABLES:
                model.__table__.create(connection, checkfirst=True)
            if connection.exec_driver_sql("PRAGMA foreign_key_check").all():
                raise RuntimeError(f"Foreign key check failed; backup: {backup}")
    except Exception:
        raise
    return backup


def main() -> None:
    parser = argparse.ArgumentParser(description="Install infrastructure tables on a synthetic SQLite target")
    parser.add_argument("--database", required=True, help="Existing synthetic SQLite database; no default")
    parser.add_argument("--authorize-test-use", action="store_true", help="Explicitly authorize isolated synthetic test use")
    args = parser.parse_args()
    target = Path(args.database).resolve()
    if not target.is_file():
        parser.error(f"database target does not exist: {target}")
    engine = make_engine(f"sqlite:///{target.as_posix()}")
    try:
        backup = upgrade_infrastructure_schema(engine, authorize_test_use=args.authorize_test_use)
        print(f"infrastructure_schema={'upgraded' if backup else 'current'} backup={backup or 'none'}")
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
