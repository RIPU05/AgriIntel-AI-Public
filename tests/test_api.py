"""Synthetic rows only; no automated test touches the local research database."""

import hashlib
from dataclasses import replace
from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event, func, select
from sqlalchemy.exc import IntegrityError

from agriintel import imports, models
from agriintel.api import create_app
from agriintel.database import initialize, make_engine, session_factory
from agriintel.repository import persist_import


PDF = b"%PDF-1.4\nsynthetic test source\n"
CSV = ("page_number,row_number,state,district,fpo_name,registration_date,source_excerpt\n"
       "1,1,Test State,Alpha,Synthetic A,,Synthetic excerpt A\n"
       "1,2,Test State,Beta,Synthetic B,2020-01-02,Synthetic excerpt B\n")
SOURCE_ID = "synthetic_test_source"


@pytest.fixture
def client(tmp_path, monkeypatch):
    source = replace(next(iter(imports.SOURCES.values())), id=SOURCE_ID,
        source_sha256=hashlib.sha256(PDF).hexdigest(), title="Synthetic test source")
    monkeypatch.setitem(imports.SOURCES, SOURCE_ID, source)
    app = create_app(f"sqlite:///{(tmp_path / 'test.sqlite3').as_posix()}",
        ingestion_mode="local", allow_test_client=True)
    with TestClient(app) as test_client:
        yield test_client


def upload(client, csv=CSV, pdf=PDF):
    return client.post("/api/v1/imports", data={"source_id": SOURCE_ID, "retrieved_on": "2026-12-02"},
        files={"review_file": ("review.csv", csv, "text/csv"), "source_pdf": ("source.pdf", pdf, "application/pdf")})


def test_health_initial_database_and_empty_lists(client):
    assert client.get("/health").json() == {"status": "ok"}
    assert client.get("/api/v1/sources").json() == []
    assert client.get("/api/v1/records").json() == []
    assert client.get("/api/v1/statistics").json()["total_records"] == 0
    assert client.get("/openapi.json").status_code == 404


def test_import_provenance_queries_and_statistics(client):
    result = upload(client)
    assert result.status_code == 201, result.text
    assert result.json()["record_count"] == 2
    assert result.json()["inserted_count"] == 2
    source = client.get(f"/api/v1/sources/{SOURCE_ID}").json()
    assert source["source_sha256"] == hashlib.sha256(PDF).hexdigest()
    assert source["publication_date"] is None
    assert source["retrieval_date"] == "2026-12-02"
    rows = client.get("/api/v1/records").json()
    assert [r["id"] for r in rows] == sorted(r["id"] for r in rows)
    assert rows[0]["raw_registration_date"] == ""  # Empty cell preserved verbatim.
    assert rows[0]["normalized_registration_date"] is None
    assert rows[0]["source_excerpt"] == "Synthetic excerpt A"
    assert rows[0]["raw_values"]["row_number"] == "1"
    assert client.get(f"/api/v1/records/{rows[0]['id']}").json() == rows[0]
    assert len(client.get("/api/v1/records", params={"district": "Beta"}).json()) == 1
    assert len(client.get("/api/v1/records", params={"review_status": "needs_review"}).json()) == 1
    assert len(client.get("/api/v1/records", params={"search": "synthetic b"}).json()) == 1
    assert client.get("/api/v1/records", params={"limit": 1, "offset": 1}).json() == rows[1:]
    assert client.get("/api/v1/districts").json() == ["Alpha", "Beta"]
    stats = client.get("/api/v1/statistics").json()
    assert stats == {"total_records": 2, "review_status_counts": {"extracted": 1, "needs_review": 1},
                     "total_sources": 1, "total_imports": 1}
    assert len(client.get("/api/v1/imports").json()) == 1
    assert client.get(f"/api/v1/imports/{result.json()['id']}").status_code == 200


def test_hash_rejection_invalid_import_and_rollback(client):
    assert upload(client, pdf=b"wrong").status_code == 400
    assert upload(client, csv="wrong,headers\na,b\n").status_code == 400
    assert upload(client, csv=CSV.replace("1,2,Test State", ",2,Test State")).status_code == 400
    assert client.get("/api/v1/statistics").json()["total_records"] == 0
    assert client.get("/api/v1/sources").json() == []
    assert client.get("/api/v1/imports").json() == []
    assert client.get("/api/v1/records", params={"limit": 0}).status_code == 422


def test_idempotency_and_conflicting_claim(client):
    first = upload(client).json()
    assert upload(client).json()["id"] == first["id"]
    assert client.get("/api/v1/statistics").json()["total_records"] == 2
    altered = CSV.replace("Synthetic A,,Synthetic excerpt A", "Synthetic A revised,,Synthetic excerpt A")
    second = upload(client, csv=altered).json()
    assert second["inserted_count"] == 1
    assert second["skipped_count"] == 1
    assert client.get("/api/v1/statistics").json()["total_records"] == 3
    assert len(client.get("/api/v1/records", params={"district": "Alpha"}).json()) == 2


def test_file_validation_and_no_server_path(client):
    assert client.post("/api/v1/imports", data={"source_id": SOURCE_ID, "retrieved_on": "2026-12-02",
        "review_file": "C:/private.csv"}).status_code == 422
    assert client.post("/api/v1/imports", data={"source_id": SOURCE_ID, "retrieved_on": "2026-12-02"},
        files={"review_file": ("../../evil.txt", CSV), "source_pdf": ("source.pdf", PDF)}).status_code == 400
    assert upload(client, csv="x" * (10 * 1024 * 1024 + 1)).status_code == 400
    assert client.post("/api/v1/imports", data={"source_id": "not_registered", "retrieved_on": "2026-12-02"},
        files={"review_file": ("review.csv", CSV), "source_pdf": ("source.pdf", PDF)}).status_code == 400
    assert client.post("/api/v1/imports", data={"source_id": SOURCE_ID, "retrieved_on": "2026-12-02"},
        files={"review_file": ("review.xlsx", b"not a workbook"), "source_pdf": ("source.pdf", PDF)}).status_code == 400


def test_database_failure_rolls_back_all_rows(tmp_path, monkeypatch):
    source = replace(next(iter(imports.SOURCES.values())), id=SOURCE_ID,
        source_sha256=hashlib.sha256(PDF).hexdigest())
    monkeypatch.setitem(imports.SOURCES, SOURCE_ID, source)
    pdf = tmp_path / "source.pdf"
    review = tmp_path / "review.csv"
    pdf.write_bytes(PDF)
    review.write_text(CSV)
    engine = make_engine(f"sqlite:///{(tmp_path / 'rollback.sqlite3').as_posix()}")
    initialize(engine)

    def fail_run(*_):
        raise RuntimeError("synthetic database failure")

    event.listen(models.ImportRun, "before_insert", fail_run)
    try:
        with session_factory(engine)() as session:
            with pytest.raises(RuntimeError, match="synthetic database failure"):
                persist_import(session, source_id=SOURCE_ID, pdf_path=pdf, input_path=review,
                    retrieved_on=date(2026, 12, 2))
            session.rollback()
            assert session.scalar(select(func.count()).select_from(models.Source)) == 0
            assert session.scalar(select(func.count()).select_from(models.FpoRecord)) == 0
            assert session.scalar(select(func.count()).select_from(models.ImportRun)) == 0
    finally:
        event.remove(models.ImportRun, "before_insert", fail_run)
        engine.dispose()


def test_unreviewed_verification_is_rejected(client):
    upload(client)
    record_id = client.get("/api/v1/records").json()[0]["id"]
    # The API has no promotion endpoint; the database also blocks direct promotion.
    with session_factory(client.app.state.engine)() as session:
        with pytest.raises(IntegrityError):
            with session.begin():
                session.get(models.FpoRecord, record_id).review_status = "human_verified"
    assert client.get(f"/api/v1/records/{record_id}").json()["review_status"] == "needs_review"
