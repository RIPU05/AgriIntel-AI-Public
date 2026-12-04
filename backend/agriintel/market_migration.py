"""Explicit local market-arrival schema upgrade; never run automatically."""

from __future__ import annotations

import argparse
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from . import models
from .database import make_engine, market_schema_installed


def upgrade_market_schema(engine):
    """Install market tables after an ignored SQLite backup.

    The caller must provide a file-backed, explicitly selected target.  Normal
    application initialization intentionally excludes these tables.
    """
    if engine.dialect.name != "sqlite":
        raise ValueError("Market schema upgrade supports SQLite only")
    database = engine.url.database
    if not database or database == ":memory:":
        raise ValueError("Market schema upgrade requires a file-backed SQLite database")
    target = Path(database)
    if not target.is_file():
        raise FileNotFoundError(f"Market migration target does not exist: {target}")
    with engine.connect() as connection:
        existing = {
            row[0]
            for row in connection.exec_driver_sql(
                "SELECT name FROM sqlite_master WHERE type='table' AND name IN ('market_arrivals','market_arrival_import_runs')"
            )
        }
    if existing and existing != {"market_arrivals", "market_arrival_import_runs"}:
        raise RuntimeError("Market schema is partially installed; refusing automatic repair")
    if market_schema_installed(engine):
        return None
    backup = target.with_name(target.stem + ".pre-market-" + datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S%f") + target.suffix)
    with sqlite3.connect(target) as original, sqlite3.connect(backup) as saved:
        original.backup(saved)
    with engine.begin() as connection:
        models.MarketArrivalImportRun.__table__.create(connection, checkfirst=True)
        models.MarketArrival.__table__.create(connection, checkfirst=True)
        violations = connection.exec_driver_sql("PRAGMA foreign_key_check").all()
        if violations:
            raise RuntimeError(f"Foreign key check failed; backup: {backup}")
    return backup


def main() -> None:
    parser = argparse.ArgumentParser(description="Install market-arrival tables on an existing SQLite target")
    parser.add_argument("--database", required=True, help="Existing SQLite database file; no default is used")
    args = parser.parse_args()
    database = Path(args.database).resolve()
    if not database.is_file():
        parser.error(f"database target does not exist: {database}")
    engine = make_engine(f"sqlite:///{database.as_posix()}")
    try:
        backup = upgrade_market_schema(engine)
        print(f"market_schema={'upgraded' if backup else 'current'} backup={backup or 'none'}")
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
