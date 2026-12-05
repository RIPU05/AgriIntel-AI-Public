from datetime import date
from decimal import Decimal
import subprocess
import sys

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select, text

from agriintel import models
from agriintel.api import create_app
from agriintel.database import infrastructure_schema_installed, initialize, make_engine, session_factory
from agriintel.infrastructure.cold_chain_projects import parse_cold_chain_projects_fixture
from agriintel.infrastructure.cold_storage_statistics import parse_cold_storage_statistics_fixture
from agriintel.infrastructure.warehouse_directory import parse_warehouse_directory_fixture
import agriintel.infrastructure_migration as infrastructure_migration
from agriintel.infrastructure_migration import GENUINE_DATABASE_SHA256, upgrade_infrastructure_schema
from agriintel.infrastructure_persistence import persist_infrastructure_candidates


def _results():
    warehouse = parse_warehouse_directory_fixture("1|Fictional North|Synthetic Depot|Ignored Name|+1-000|x@y.invalid\n2||Second Depot|Ignored|+2|z")
    warehouse = warehouse.model_copy(update={"source_id": "synthetic_warehouse_source", "source_sha256": "synthetic-warehouse"})
    warehouse = warehouse.model_copy(update={"candidates": [row.model_copy(update={"source_id": "synthetic_warehouse_source", "source_sha256": "synthetic-warehouse"}) for row in warehouse.candidates]})
    cold = parse_cold_storage_statistics_fixture("measure|category|value|unit|category_level|reference_period|district\nfacility_count|all|0|stores|state|2013-14|\nstorage_capacity|all|9999999999999999.9999|metric tonne|state|2013-14|\ncapacity_utilization|all|-|percent|state|2013-14|")
    cold = cold.model_copy(update={"source_id": "synthetic_cold_source", "source_sha256": "synthetic-cold", "candidates": [row.model_copy(update={"source_id": "synthetic_cold_source", "source_sha256": "synthetic-cold"}) for row in cold.candidates]})
    project = parse_cold_chain_projects_fixture("row_number|project_name|project_id|district|state|category|project_cost|revised_grant|status\n1|Fictional Packhouse|P1|Fictional North|Rajasthan|cold chain|1.2500|0.5000|Completed\n2|Fictional Hub||Fictional South|Rajasthan|cold chain|-|-|Unknown")
    project = project.model_copy(update={"source_id": "synthetic_project_source", "source_sha256": "synthetic-project", "candidates": [row.model_copy(update={"source_id": "synthetic_project_source", "source_sha256": "synthetic-project"}) for row in project.candidates]})
    return warehouse, cold, project


def _session(tmp_path):
    path = tmp_path / "synthetic-infrastructure.sqlite3"
    engine = make_engine(f"sqlite:///{path.as_posix()}")
    initialize(engine)
    upgrade_infrastructure_schema(engine, authorize_test_use=True)
    return engine, session_factory(engine)()


def test_migration_requires_explicit_existing_synthetic_target(tmp_path):
    missing = subprocess.run([sys.executable, "-m", "agriintel.infrastructure_migration"], capture_output=True, text=True)
    assert missing.returncode != 0 and "--database" in missing.stderr
    absent = tmp_path / "absent.sqlite3"
    result = subprocess.run([sys.executable, "-m", "agriintel.infrastructure_migration", "--database", str(absent), "--authorize-test-use"], capture_output=True, text=True)
    assert result.returncode != 0 and "does not exist" in result.stderr


def test_migration_is_idempotent_and_preserves_existing_tables(tmp_path):
    engine, session = _session(tmp_path)
    assert infrastructure_schema_installed(engine)
    assert upgrade_infrastructure_schema(engine, authorize_test_use=True) is None
    with engine.connect() as connection:
        assert connection.execute(text("select 1 from sqlite_master where type='table' and name='fpo_records'")).scalar() == 1
        assert connection.exec_driver_sql("PRAGMA foreign_key_check").all() == []
    session.close(); engine.dispose()


def test_migration_rejects_genuine_database_identity(tmp_path, monkeypatch):
    target = tmp_path / "synthetic-target.sqlite3"
    target.write_bytes(b"synthetic database")
    engine = make_engine(f"sqlite:///{target.as_posix()}")
    monkeypatch.setattr(infrastructure_migration, "sha256_file", lambda path: GENUINE_DATABASE_SHA256)
    with pytest.raises(PermissionError, match="Genuine AgriIntel database"):
        upgrade_infrastructure_schema(engine, authorize_test_use=True)
    engine.dispose()


def test_persistence_is_guarded_private_safe_exact_and_idempotent(tmp_path):
    engine, session = _session(tmp_path)
    warehouse, cold, project = _results()
    with pytest.raises(PermissionError):
        persist_infrastructure_candidates(session, result=warehouse, retrieved_on=date(2026, 12, 4))
    first = persist_infrastructure_candidates(session, result=cold, retrieved_on=date(2026, 12, 4), authorize_persistence=True, authorize_source_use=True)
    replay = persist_infrastructure_candidates(session, result=cold, retrieved_on=date(2026, 12, 4), authorize_persistence=True, authorize_source_use=True)
    persist_infrastructure_candidates(session, result=warehouse, retrieved_on=date(2026, 12, 4), authorize_persistence=True, authorize_source_use=True)
    persist_infrastructure_candidates(session, result=project, retrieved_on=date(2026, 12, 4), authorize_persistence=True, authorize_source_use=True)
    assert first.inserted_count == 3 and replay.already_imported
    value = session.scalar(select(models.InfrastructureColdStorageStatistic).where(models.InfrastructureColdStorageStatistic.original_numeric_value.like("9999%")))
    assert value and value.parsed_decimal_text == "9999999999999999.9999"
    assert session.scalar(select(models.InfrastructureColdStorageStatistic).where(models.InfrastructureColdStorageStatistic.original_numeric_value == "0")).parsed_decimal_text == "0"
    assert session.scalar(select(models.InfrastructureWarehouse.original_warehouse_location).where(models.InfrastructureWarehouse.id == 1)) == "Synthetic Depot"
    assert not hasattr(session.get(models.InfrastructureWarehouse, 1), "contact_person")
    session.close(); engine.dispose()


def test_genuine_source_identity_is_rejected(tmp_path):
    engine, session = _session(tmp_path)
    warehouse, _, _ = _results()
    bad = warehouse.model_copy(update={"source_id": "rswc_warehouse_contact_directory"})
    with pytest.raises(PermissionError):
        persist_infrastructure_candidates(session, result=bad, retrieved_on=date(2026, 12, 4), authorize_persistence=True, authorize_source_use=True)
    session.close(); engine.dispose()


def test_unsupported_precision_rolls_back_import_run(tmp_path):
    engine, session = _session(tmp_path)
    _, cold, _ = _results()
    too_precise = cold.candidates[1].model_copy(update={"original_numeric_value": "1.12345", "parsed_decimal_value": Decimal("1.12345")})
    invalid = cold.model_copy(update={"candidates": [cold.candidates[0], too_precise, cold.candidates[2]]})
    with pytest.raises(ValueError, match="supported Decimal precision"):
        persist_infrastructure_candidates(session, result=invalid, retrieved_on=date(2026, 12, 4), authorize_persistence=True, authorize_source_use=True)
    assert session.scalar(select(func.count()).select_from(models.InfrastructureImportRun)) == 0
    assert session.scalar(select(func.count()).select_from(models.InfrastructureColdStorageStatistic)) == 0
    session.close(); engine.dispose()


def test_readiness_and_api_queries_are_read_only_and_separate(tmp_path):
    path = tmp_path / "synthetic-api.sqlite3"
    engine = make_engine(f"sqlite:///{path.as_posix()}"); initialize(engine); upgrade_infrastructure_schema(engine, authorize_test_use=True)
    with session_factory(engine)() as session:
        for result in _results():
            persist_infrastructure_candidates(session, result=result, retrieved_on=date(2026, 12, 4), authorize_persistence=True, authorize_source_use=True)
    engine.dispose()
    app = create_app(f"sqlite:///{path.as_posix()}", allow_test_client=True)
    with TestClient(app) as client:
        assert client.get("/api/v1/infrastructure/readiness").json()["state"] == "synthetic_test_dataset"
        assert len(client.get("/api/v1/infrastructure/warehouses", params={"limit": 1}).json()) == 1
        assert client.get("/api/v1/infrastructure/cold-storage", params={"measure": "facility_count"}).json()[0]["original_numeric_value"] == "0"
        assert client.get("/api/v1/infrastructure/projects", params={"project_status": "completed"}).json()[0]["normalized_project_status"] == "completed"
        stats = client.get("/api/v1/infrastructure/statistics").json()
        assert stats["warehouse_directory_records"] == 2 and stats["cold_storage_observations"] == 3 and stats["project_records"] == 2
        assert client.get("/api/v1/infrastructure/projects/99999").status_code == 404
