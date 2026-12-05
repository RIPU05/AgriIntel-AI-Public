"""Isolated synthetic authentication and authorization checks."""

from datetime import date

from argon2 import PasswordHasher
from fastapi.testclient import TestClient
import pytest

from agriintel import models
from agriintel.api import create_app
from agriintel.database import session_factory
from test_research import _record


def configured_client(tmp_path, monkeypatch, **modes):
    monkeypatch.setenv("AGRIINTEL_OPERATOR_ID", "fictional-operator")
    monkeypatch.setenv("AGRIINTEL_OPERATOR_PASSWORD_HASH", PasswordHasher().hash("fictional-test-password"))
    app = create_app(f"sqlite:///{(tmp_path / 'synthetic-auth.sqlite3').as_posix()}",
        allow_test_client=True, enforce_auth=True, **modes)
    return TestClient(app)


def login(client):
    return client.post("/api/v1/auth/login", json={"username": "fictional-operator", "password": "fictional-test-password"})


def test_no_default_operator_and_secure_cookie_option(tmp_path, monkeypatch):
    monkeypatch.delenv("AGRIINTEL_OPERATOR_ID", raising=False)
    monkeypatch.delenv("AGRIINTEL_OPERATOR_PASSWORD_HASH", raising=False)
    path = tmp_path / "unconfigured-synthetic-auth.sqlite3"
    with TestClient(create_app(f"sqlite:///{path.as_posix()}", enforce_auth=True)) as client:
        assert login(client).status_code == 503
        assert client.get("/api/v1/records").status_code == 401
        assert client.get("/docs").status_code == 404
        assert client.get("/openapi.json").status_code == 404
        assert client.post("/api/v1/auth/login", content=b"{" + b"x" * 3000,
            headers={"Content-Type": "application/json"}).status_code == 413
    monkeypatch.setenv("AGRIINTEL_COOKIE_SECURE", "1")
    with configured_client(tmp_path, monkeypatch) as client:
        assert "secure" in login(client).headers["set-cookie"].lower()


def test_test_client_bypass_cannot_be_enabled_outside_pytest(tmp_path, monkeypatch):
    monkeypatch.delenv("PYTEST_CURRENT_TEST", raising=False)
    with pytest.raises(RuntimeError):
        create_app(f"sqlite:///{(tmp_path / 'synthetic-bypass.sqlite3').as_posix()}", allow_test_client=True)


def test_operator_login_cookie_csrf_logout_and_direct_api_denial(tmp_path, monkeypatch):
    with configured_client(tmp_path, monkeypatch) as client:
        assert client.get("/health").status_code == 200
        assert client.get("/api/v1/records").status_code == 401
        assert client.post("/api/v1/ai/research/query", json={"question": "List FPO rows"}).status_code == 401
        assert client.post("/api/v1/imports").status_code == 401
        assert client.post("/api/v1/auth/login", json={"username": "wrong", "password": "wrong"}).status_code == 401
        response = login(client)
        assert response.status_code == 200
        assert "httponly" in response.headers["set-cookie"].lower()
        assert "samesite=strict" in response.headers["set-cookie"].lower()
        records = client.get("/api/v1/records")
        assert records.status_code == 200
        assert records.headers.get("cache-control") == "no-store"
        csrf = client.get("/api/v1/auth/session").json()["csrf_token"]
        assert client.post("/api/v1/ai/research/query", json={"question": "List FPO rows"}).status_code == 403
        assert client.post("/api/v1/ai/research/query", headers={"X-CSRF-Token": csrf},
            json={"question": "List FPO rows"}).status_code == 200
        assert client.post("/api/v1/auth/logout").status_code == 403
        assert client.post("/api/v1/auth/logout", headers={"X-CSRF-Token": csrf}).status_code == 200
        assert client.get("/api/v1/records").status_code == 401


def test_expiry_rate_limit_and_disabled_gates(tmp_path, monkeypatch):
    with configured_client(tmp_path, monkeypatch, review_mode="read_only", ingestion_mode="read_only", export_mode="read_only") as client:
        for _ in range(5):
            assert client.post("/api/v1/auth/login", json={"username": "fictional-operator", "password": "wrong"}).status_code == 401
        assert login(client).status_code == 429
        client.app.state.operator_auth.failures.clear()
        assert login(client).status_code == 200
        csrf = client.get("/api/v1/auth/session").json()["csrf_token"]
        headers = {"X-CSRF-Token": csrf}
        assert client.get("/api/v1/review/readiness").json()["reviewer_identity"] == "authenticated_operator"
        assert client.post("/api/v1/records/1/review", headers=headers, json={
            "action": "request_review", "reason": "Fictional review reason", "evidence_checked": False,
            "expected_status": "extracted", "expected_updated_at": "2026-12-05T00:00:00Z"}).status_code == 503
        assert client.post("/api/v1/imports", headers=headers).status_code == 503
        assert client.post("/api/v1/reports/export", headers=headers, json={"format": "csv", "confirmed": True}).status_code == 503
        assert client.post("/api/v1/ai/evidence-analysis", headers=headers, json={"record_id": 1, "question": "Explain"}).status_code == 503
        restricted = client.get("/api/v1/ingestion/readiness", params={"source_id": "unregistered_source"}).json()
        assert restricted["source_supported"] is False
        assert restricted["writes_enabled"] is False
        auth = client.app.state.operator_auth
        digest = next(iter(auth.sessions))
        operator, token, _ = auth.sessions[digest]
        auth.sessions[digest] = (operator, token, 0)
        assert client.get("/api/v1/records").status_code == 401


def test_review_identity_cannot_be_spoofed(tmp_path, monkeypatch):
    with configured_client(tmp_path, monkeypatch, review_mode="local") as client:
        with session_factory(client.app.state.engine)() as session, session.begin():
            session.add(models.Source(id="synthetic_auth_source", title="Fictional source",
                publisher="Fictional Research Office", original_url="https://synthetic.invalid/source",
                publication_date=None, retrieval_date=date(2026, 12, 5), source_sha256="a" * 64,
                reference_period_notes="Fictional historical listing"))
            session.add(_record("synthetic_auth_source", district="Fictional North", name="Fictional Cooperative",
                status="extracted", raw_date="2020-01-01", normalized_date=date(2020, 1, 1)))
        assert login(client).status_code == 200
        csrf = client.get("/api/v1/auth/session").json()["csrf_token"]
        record = client.get("/api/v1/records").json()[0]
        response = client.post(f"/api/v1/records/{record['id']}/review", headers={"X-CSRF-Token": csrf}, json={
            "action": "request_review", "reviewer": "Spoofed Person", "reason": "Fictional source checked",
            "evidence_checked": False, "expected_status": record["review_status"],
            "expected_updated_at": record["updated_at"]})
        assert response.status_code == 200, response.text
        assert response.json()["event"]["reviewer"] == "fictional-operator"


def test_permitted_synthetic_export_requires_operator_and_csrf(tmp_path, monkeypatch):
    with configured_client(tmp_path, monkeypatch, export_mode="local") as client:
        with session_factory(client.app.state.engine)() as session, session.begin():
            session.add(models.Source(id="synthetic_export_source", title="Fictional export source",
                publisher="Fictional Research Office", original_url="https://synthetic.invalid/export",
                publication_date=None, retrieval_date=date(2026, 12, 5), source_sha256="d" * 64,
                reference_period_notes="Fictional historical listing"))
            session.add(_record("synthetic_export_source", district="Fictional North",
                name="Fictional Export Cooperative", status="extracted", raw_date=None, normalized_date=None))
        assert client.post("/api/v1/reports/export", json={"format": "csv", "confirmed": True}).status_code == 401
        assert login(client).status_code == 200
        assert client.get("/api/v1/reports/readiness").json()["enabled"] is True
        assert client.post("/api/v1/reports/export", json={"format": "csv", "confirmed": True}).status_code == 403
        csrf = client.get("/api/v1/auth/session").json()["csrf_token"]
        exported = client.post("/api/v1/reports/export", headers={"X-CSRF-Token": csrf},
            json={"format": "csv", "confirmed": True})
        assert exported.status_code == 200
        assert b"Fictional Export Cooperative" in exported.content
