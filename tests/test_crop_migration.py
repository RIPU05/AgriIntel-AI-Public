import subprocess
import sys

from sqlalchemy import text

from agriintel.database import crop_schema_installed, initialize, make_engine, upgrade_crop_schema


def test_crop_migration_requires_target_and_preserves_existing_tables(tmp_path):
    missing = subprocess.run([sys.executable, "-m", "agriintel.crop_migration"], capture_output=True, text=True)
    assert missing.returncode != 0
    assert "--database" in missing.stderr

    path = tmp_path / "synthetic-migration.sqlite3"
    engine = make_engine(f"sqlite:///{path.as_posix()}")
    initialize(engine)
    assert not crop_schema_installed(engine)
    backup = upgrade_crop_schema(engine)
    assert backup and backup.exists()
    assert crop_schema_installed(engine)
    assert upgrade_crop_schema(engine) is None
    with engine.connect() as connection:
        assert connection.execute(text("select 1 from sqlite_master where type='table' and name='fpo_records'")).scalar() == 1
        assert connection.exec_driver_sql("PRAGMA foreign_key_check").all() == []
    engine.dispose()
