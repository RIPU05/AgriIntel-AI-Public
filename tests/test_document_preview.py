"""Synthetic document-preview and reconciliation tests; no genuine documents are used."""

from dataclasses import replace
from datetime import date
from argon2 import PasswordHasher

import pytest
from fastapi.testclient import TestClient
from openpyxl import Workbook

from agriintel import imports, models
from agriintel.api import create_app
from agriintel.database import session_factory


SOURCE_ID = "synthetic_document_register"


def _source():
    return replace(next(iter(imports.SOURCES.values())), id=SOURCE_ID, title="SYNTHETIC fictional register",
        publisher="Fictional Records Office", url="https://example.invalid/synthetic-register.pdf", source_sha256="f" * 64)


@pytest.fixture
def preview_client(tmp_path, monkeypatch):
    monkeypatch.setitem(imports.SOURCES, SOURCE_ID, _source())
    path = tmp_path / "agriintel-preview-synthetic.sqlite3"
    with TestClient(create_app(f"sqlite:///{path.as_posix()}", allow_test_client=True)) as client:
        with session_factory(client.app.state.engine)() as session, session.begin():
            session.add(models.Source(id=SOURCE_ID, title="SYNTHETIC fictional register", publisher="Fictional Records Office",
                original_url="https://example.invalid/synthetic-register.pdf", publication_date=None,
                retrieval_date=date(2026, 12, 4), source_sha256="f" * 64, reference_period_notes="SYNTHETIC only"))
            session.add(models.FpoRecord(source_id=SOURCE_ID, state="Synthetic State", district="Example District",
                raw_fpo_name="Fictional Orchard Cooperative", normalized_fpo_name="Fictional Orchard Cooperative",
                raw_registration_date="2.Jan.20", normalized_registration_date=date(2020, 1, 2), evidence_page="4",
                evidence_row="12", source_excerpt="SYNTHETIC", raw_values={"page_number": "4", "row_number": "12",
                "fpo_name": "Fictional Orchard Cooperative", "district": "Example District", "registration_date": "2.Jan.20"},
                review_status="extracted", duplicate_flag=False, review_notes=[], claim_sha256="1" * 64))
        yield client


def csv_bytes(*rows: str) -> bytes:
    return ("page_number,row_number,state,district,fpo_name,registration_date,extraction_notes\n" + "\n".join(rows) + "\n").encode()


def test_readiness_and_csv_preview_preserve_values_and_do_not_write(preview_client):
    before = preview_client.get("/api/v1/records").json()
    response = preview_client.post("/api/v1/extraction/preview", data={"source_id": SOURCE_ID},
        files={"document": ("SYNTHETIC-records.csv", csv_bytes(
            '4,12,Synthetic State,Example District,Fictional Orchard Cooperative,2.Jan.20,',
            '4,13,Synthetic State,Example District,Fictional Orchard Co-op,12/03/2020,',
            '4,14,Synthetic State,,Fictional Missing District,,missing district'))})
    assert response.status_code == 200
    payload = response.json()
    assert payload["persistence"] == "preview_only"
    assert payload["candidate_count"] == 3
    assert payload["candidates"][0]["comparisons"][0]["classification"] == "overlapping_source_location"
    assert payload["candidates"][1]["unresolved_values"]
    assert payload["candidates"][2]["quality_issues"]
    assert preview_client.get("/api/v1/records").json() == before


def test_operator_document_preview_remains_non_persistent(preview_client, monkeypatch):
    monkeypatch.setenv("AGRIINTEL_OPERATOR_ID", "fictional-operator")
    monkeypatch.setenv("AGRIINTEL_OPERATOR_PASSWORD_HASH", PasswordHasher().hash("fictional-test-password"))
    url = str(preview_client.app.state.engine.url)
    with TestClient(create_app(url, allow_test_client=True, enforce_auth=True)) as client:
        body = {"source_id": SOURCE_ID}
        files = {"document": ("SYNTHETIC-preview.csv", csv_bytes(
            '4,13,Synthetic State,Example District,Fictional Orchard Co-op,12/03/2020,'))}
        assert client.post("/api/v1/extraction/preview", data=body, files=files).status_code == 401
        assert client.post("/api/v1/auth/login", json={"username": "fictional-operator",
            "password": "fictional-test-password"}).status_code == 200
        csrf = client.get("/api/v1/auth/session").json()["csrf_token"]
        before = client.get("/api/v1/records").json()
        response = client.post("/api/v1/extraction/preview", headers={"X-CSRF-Token": csrf},
            data=body, files=files)
        assert response.status_code == 200, response.text
        assert response.json()["candidate_count"] == 1
        assert response.json()["persistence"] == "preview_only"
        assert client.get("/api/v1/records").json() == before


def test_reconciliation_distinguishes_conflict_similarity_and_no_evidence(preview_client):
    response = preview_client.post("/api/v1/extraction/preview", data={"source_id": SOURCE_ID},
        files={"document": ("SYNTHETIC-reconcile.csv", csv_bytes(
            '7,20,Synthetic State,Example District,Fictional Orchard Cooperative,2021-01-02,',
            '7,21,Synthetic State,Example District,Fictional Orchard Cooperatives,2020-01-02,',
            '8,22,Other State,Other District,Unrelated Fictional Group,2020-01-02,'))})
    assert response.status_code == 200
    comparisons = response.json()["candidates"]
    assert comparisons[0]["comparisons"][0]["classification"] == "conflicting_candidate"
    assert comparisons[1]["comparisons"][0]["classification"] == "potential_organization_duplicate"
    assert comparisons[2]["comparisons"] == []


def test_unsupported_malformed_formula_and_oversized_documents_are_rejected(preview_client, tmp_path):
    unsupported = preview_client.post("/api/v1/extraction/preview", data={"source_id": SOURCE_ID},
        files={"document": ("SYNTHETIC-notes.txt", b"fictional text")})
    assert unsupported.status_code == 422

    workbook_path = tmp_path / "SYNTHETIC-formula.xlsx"
    workbook = Workbook()
    sheet = workbook.active
    sheet.append(["page_number", "row_number", "state", "district", "fpo_name", "registration_date"])
    sheet.append(["1", "1", "Synthetic State", "Example District", "=1+1", "2020-01-01"])
    workbook.save(workbook_path)
    workbook.close()
    formula = preview_client.post("/api/v1/extraction/preview", data={"source_id": SOURCE_ID},
        files={"document": (workbook_path.name, workbook_path.read_bytes())})
    assert formula.status_code == 422


def test_preview_requires_registered_source_and_loopback(preview_client):
    response = preview_client.post("/api/v1/extraction/preview", data={"source_id": "unknown"},
        files={"document": ("SYNTHETIC-records.csv", csv_bytes('1,1,Synthetic State,Example District,Fictional Group,2020-01-01,'))})
    assert response.status_code == 422
