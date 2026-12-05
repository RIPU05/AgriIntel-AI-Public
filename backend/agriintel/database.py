"""SQLite configuration; callers control transaction boundaries."""

import os
from pathlib import Path
import sqlite3
from datetime import datetime, timezone

from sqlalchemy import MetaData, create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker


class Base(DeclarativeBase):
    pass


def make_engine(url: str | None = None):
    if url is None:
        url = os.getenv("AGRIINTEL_DATABASE_URL", "sqlite:///data/local/agriintel.sqlite3")
    if url.startswith("sqlite:///") and url != "sqlite:///:memory:":
        Path(url.removeprefix("sqlite:///" )).parent.mkdir(parents=True, exist_ok=True)
    engine = create_engine(url, connect_args={"check_same_thread": False} if url.startswith("sqlite:") else {})
    if url.startswith("sqlite:"):
        @event.listens_for(engine, "connect")
        def enable_foreign_keys(connection, _):
            connection.execute("PRAGMA foreign_keys=ON")
    return engine


def make_read_only_engine(url: str):
    """Open an existing SQLite file without permitting startup DDL or connection writes."""
    if not url.startswith("sqlite:///") or url == "sqlite:///:memory:":
        raise ValueError("Read-only preview requires a file-backed SQLite URL")
    path = Path(url.removeprefix("sqlite:///" )).resolve()
    engine = create_engine(f"sqlite:///file:{path.as_posix()}?mode=ro&uri=true",
        connect_args={"check_same_thread": False})

    @event.listens_for(engine, "connect")
    def enforce_read_only(connection, _):
        connection.execute("PRAGMA query_only=ON")

    return engine


def initialize(engine):
    from . import models  # noqa: F401
    # Crop persistence is a separately approved migration; normal startup must not
    # create its table on the genuine legacy database.
    excluded = {"crop_statistics", "market_arrivals", "market_arrival_import_runs",
                "infrastructure_import_runs", "infrastructure_warehouses",
                "infrastructure_cold_storage_statistics", "infrastructure_projects"}
    tables = [table for table in Base.metadata.sorted_tables if table.name not in excluded]
    Base.metadata.create_all(engine, tables=tables)
    with engine.begin() as connection:
        columns = {row[1] for row in connection.exec_driver_sql("PRAGMA table_info(verification_events)")}
        if "evidence_checked" not in columns:
            return  # Legacy database remains readable until explicit upgrade.
        connection.exec_driver_sql("""CREATE TRIGGER IF NOT EXISTS require_review_event_insert
        BEFORE INSERT ON fpo_records WHEN NEW.review_status = 'human_verified'
        BEGIN SELECT RAISE(ABORT, 'human verification requires an event'); END""")
        connection.exec_driver_sql("""CREATE TRIGGER IF NOT EXISTS require_review_event_update
        BEFORE UPDATE OF review_status ON fpo_records
        WHEN NEW.review_status = 'human_verified' AND OLD.review_status != 'human_verified'
        AND NOT EXISTS (SELECT 1 FROM verification_events WHERE record_id = NEW.id
          AND id = (SELECT MAX(id) FROM verification_events WHERE record_id = NEW.id)
          AND previous_status = OLD.review_status
          AND new_status = 'human_verified' AND evidence_checked = 1)
        BEGIN SELECT RAISE(ABORT, 'human verification requires an event'); END""")


def needs_review_upgrade(engine):
    """Detect the previous blanket verification check without changing data."""
    if engine.dialect.name != "sqlite":
        raise ValueError("Review upgrade supports SQLite only")
    with engine.connect() as connection:
        sql = connection.exec_driver_sql("SELECT sql FROM sqlite_master WHERE type='table' AND name='fpo_records'").scalar()
        if not sql:
            return False
        columns = {row[1] for row in connection.exec_driver_sql("PRAGMA table_info(verification_events)")}
        return "no_unreviewed_verification" in sql or "previous_values" not in columns


def upgrade_review_schema(engine):
    """Back up and transactionally upgrade a v1 SQLite file; never drop records."""
    from . import models
    if not needs_review_upgrade(engine):
        return None
    database = engine.url.database
    if not database or database == ":memory:":
        raise ValueError("Upgrade requires a file-backed SQLite database")
    backup = Path(database).with_name(Path(database).stem + ".pre-review-" +
        datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S%f") + ".sqlite3")
    with sqlite3.connect(database) as original, sqlite3.connect(backup) as saved:
        original.backup(saved)
    with engine.connect() as connection:
        connection.exec_driver_sql("PRAGMA foreign_keys=OFF")
        connection.commit()
        try:
            with connection.begin():
                sql = connection.exec_driver_sql("SELECT sql FROM sqlite_master WHERE type='table' AND name='fpo_records'").scalar()
                if "no_unreviewed_verification" in sql:
                    metadata = MetaData()
                    models.Source.__table__.to_metadata(metadata)
                    migrated = models.FpoRecord.__table__.to_metadata(metadata, name="fpo_records_upgrade")
                    migrated.create(connection)
                    columns = [column.name for column in models.FpoRecord.__table__.columns]
                    names = ", ".join(columns)
                    connection.exec_driver_sql(f"INSERT INTO fpo_records_upgrade ({names}) SELECT {names} FROM fpo_records")
                    connection.exec_driver_sql("DROP TABLE fpo_records")
                    connection.exec_driver_sql("ALTER TABLE fpo_records_upgrade RENAME TO fpo_records")
                columns = {row[1] for row in connection.exec_driver_sql("PRAGMA table_info(verification_events)")}
                for name, kind in (("previous_values", "JSON"), ("corrected_values", "JSON"), ("evidence_checked", "BOOLEAN")):
                    if name not in columns:
                        connection.exec_driver_sql(f"ALTER TABLE verification_events ADD COLUMN {name} {kind}")
        finally:
            connection.exec_driver_sql("PRAGMA foreign_keys=ON")
    initialize(engine)
    with engine.connect() as connection:
        violations = connection.exec_driver_sql("PRAGMA foreign_key_check").all()
        if violations:
            raise RuntimeError(f"Foreign key check failed; backup: {backup}")
    return backup


def session_factory(engine):
    return sessionmaker(bind=engine, expire_on_commit=False)


def crop_schema_installed(engine) -> bool:
    with engine.connect() as connection:
        return bool(connection.exec_driver_sql(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='crop_statistics'"
        ).scalar())


def market_schema_installed(engine) -> bool:
    with engine.connect() as connection:
        arrivals = connection.exec_driver_sql(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='market_arrivals'"
        ).scalar()
        runs = connection.exec_driver_sql(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='market_arrival_import_runs'"
        ).scalar()
        return bool(arrivals and runs)


def infrastructure_schema_installed(engine) -> bool:
    required = {"infrastructure_import_runs", "infrastructure_warehouses",
                "infrastructure_cold_storage_statistics", "infrastructure_projects"}
    with engine.connect() as connection:
        names = {row[0] for row in connection.exec_driver_sql(
            "SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'infrastructure_%'"
        )}
    return required <= names


def upgrade_crop_schema(engine):
    """Install crop_statistics after making an ignored SQLite backup.

    This function is intentionally never called by API startup or crop persistence.
    """
    from . import models

    if engine.dialect.name != "sqlite":
        raise ValueError("Crop schema upgrade supports SQLite only")
    database = engine.url.database
    if not database or database == ":memory:":
        raise ValueError("Crop schema upgrade requires a file-backed SQLite database")
    if not Path(database).is_file():
        raise FileNotFoundError(f"Crop migration target does not exist: {database}")
    if crop_schema_installed(engine):
        return None
    backup = Path(database).with_name(Path(database).stem + ".pre-crop-" + datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S%f") + ".sqlite3")
    with sqlite3.connect(database) as original, sqlite3.connect(backup) as saved:
        original.backup(saved)
    with engine.begin() as connection:
        models.CropStatistic.__table__.create(connection, checkfirst=True)
    return backup
