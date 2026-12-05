"""Review capability must be inspectable without attempting a write."""

from fastapi.testclient import TestClient
from argon2 import PasswordHasher

from agriintel.api import create_app


def test_review_readiness_defaults_to_read_only(tmp_path):
    url = f"sqlite:///{(tmp_path / 'readiness.sqlite3').as_posix()}"
    with TestClient(create_app(url, allow_test_client=True)) as client:
        response = client.get("/api/v1/review/readiness")
        assert response.status_code == 200, response.text
        state = response.json()
        assert state["state"] == "read_only"
        assert state["schema_compatible"] is True
        assert state["writes_enabled"] is False
        assert state["reviewer_identity"] == "self_reported"
        assert "Local review mode not enabled" in state["prerequisites"]
        assert "approve" in state["actions_by_status"]["extracted"]
        assert state["transitions"]["approve"]["extracted"] == "human_verified"


def test_local_mode_requires_loopback_client(tmp_path, monkeypatch):
    url = f"sqlite:///{(tmp_path / 'local.sqlite3').as_posix()}"
    monkeypatch.setenv("AGRIINTEL_OPERATOR_ID", "fictional-operator")
    monkeypatch.setenv("AGRIINTEL_OPERATOR_PASSWORD_HASH", PasswordHasher().hash("fictional-test-password"))
    with TestClient(create_app(url, review_mode="local", enforce_auth=True)) as client:
        assert client.post("/api/v1/auth/login", json={"username": "fictional-operator", "password": "fictional-test-password"}).status_code == 200
        state = client.get("/api/v1/review/readiness").json()
        assert state["state"] == "read_only"
        assert state["writes_enabled"] is False
        assert "Loopback client required" in state["prerequisites"]
        assert "Isolated test copy required" in state["prerequisites"]
    with TestClient(create_app(url, review_mode="local", allow_test_client=True)) as client:
        state = client.get("/api/v1/review/readiness").json()
        assert state["state"] == "local_review_available"
        assert state["writes_enabled"] is True
