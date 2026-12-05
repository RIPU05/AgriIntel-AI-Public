"""Normal API startup must support a genuine-safe, file-backed read-only mode."""

import hashlib

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from agriintel.api import create_app
from test_crop_api import _install_synthetic_db


def test_read_only_startup_never_initializes_or_writes(tmp_path, monkeypatch):
    path = tmp_path / "synthetic-read-only.sqlite3"
    _install_synthetic_db(path)
    before = hashlib.sha256(path.read_bytes()).hexdigest()
    monkeypatch.setenv("AGRIINTEL_DATABASE_READ_ONLY", "1")
    with TestClient(create_app(f"sqlite:///{path.as_posix()}", allow_test_client=True)) as client:
        assert client.get("/api/v1/crops/readiness").json()["state"] == "synthetic_test_dataset"
        with client.app.state.engine.connect() as connection:
            assert connection.exec_driver_sql("PRAGMA query_only").scalar() == 1
            with pytest.raises(OperationalError):
                connection.exec_driver_sql("UPDATE sources SET title='forbidden'")
    assert hashlib.sha256(path.read_bytes()).hexdigest() == before


def test_read_only_startup_refuses_missing_file(tmp_path, monkeypatch):
    monkeypatch.setenv("AGRIINTEL_DATABASE_READ_ONLY", "1")
    path = tmp_path / "no-such-database.sqlite3"
    with pytest.raises(FileNotFoundError):
        with TestClient(create_app(f"sqlite:///{path.as_posix()}")):
            pass
    assert not path.exists()
