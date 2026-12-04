import subprocess
import sys

from sqlalchemy import text

from agriintel.database import crop_schema_installed, initialize, make_engine, market_schema_installed, upgrade_crop_schema
from agriintel.market_migration import upgrade_market_schema


def test_market_migration_requires_explicit_target(tmp_path):
    missing = subprocess.run([sys.executable, "-m", "agriintel.market_migration"], capture_output=True, text=True)
    assert missing.returncode != 0
    assert "--database" in missing.stderr

    absent = tmp_path / "absent.sqlite3"
    result = subprocess.run([sys.executable, "-m", "agriintel.market_migration", "--database", str(absent)], capture_output=True, text=True)
    assert result.returncode != 0
    assert "does not exist" in result.stderr


def test_market_migration_is_explicit_backed_idempotent_and_preserves_tables(tmp_path):
    path = tmp_path / "synthetic-market-migration.sqlite3"
    engine = make_engine(f"sqlite:///{path.as_posix()}")
    initialize(engine)
    assert not market_schema_installed(engine)
    crop_backup = upgrade_crop_schema(engine)
    market_backup = upgrade_market_schema(engine)
    assert crop_backup and market_backup and market_schema_installed(engine)
    assert upgrade_market_schema(engine) is None
    with engine.connect() as connection:
        assert connection.execute(text("select 1 from sqlite_master where type='table' and name='fpo_records'")).scalar() == 1
        assert connection.execute(text("select 1 from sqlite_master where type='table' and name='crop_statistics'")).scalar() == 1
        assert connection.execute(text("select 1 from sqlite_master where type='table' and name='market_arrivals'")).scalar() == 1
        assert connection.execute(text("select 1 from sqlite_master where type='table' and name='market_arrival_import_runs'")).scalar() == 1
        assert connection.exec_driver_sql("PRAGMA foreign_key_check").all() == []
    engine.dispose()
