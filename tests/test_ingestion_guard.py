"""Synthetic ingestion contract tests; no genuine database writes."""

import hashlib
from dataclasses import replace

from fastapi.testclient import TestClient

from agriintel import imports
from agriintel.api import create_app

PDF = b"%PDF-1.4\nsynthetic source\n"
CSV = ("page_number,row_number,state,district,fpo_name,registration_date,source_excerpt\n"
       "1,1,Synthetic State,Example,Synthetic FPO,,Synthetic excerpt\n")
SOURCE = "synthetic_ingestion_source"


def upload(client, source_id=SOURCE, pdf=PDF, csv=CSV):
    return client.post("/api/v1/imports", data={"source_id": source_id, "retrieved_on": "2026-12-03"},
        files={"review_file": ("review.csv", csv), "source_pdf": ("source.pdf", pdf)})


def test_catalogue_and_default_disabled(tmp_path, monkeypatch):
    source = replace(next(iter(imports.SOURCES.values())), id=SOURCE, source_sha256=hashlib.sha256(PDF).hexdigest())
    monkeypatch.setitem(imports.SOURCES, SOURCE, source)
    with TestClient(create_app(f"sqlite:///{(tmp_path / 'ordinary.sqlite3').as_posix()}", allow_test_client=True)) as client:
        catalogue = client.get("/api/v1/source-catalogue")
        assert catalogue.status_code == 200
        entry = next(item for item in catalogue.json() if item["id"] == SOURCE)
        assert entry["extraction_support"] == "reviewed_csv_xlsx_with_matched_pdf"
        assert entry["original_url"] == source.url
        assert client.get(f"/api/v1/source-catalogue/{SOURCE}").status_code == 200
        assert client.get("/api/v1/source-catalogue/unsupported").status_code == 404
        assert "private" not in str(entry).lower()
        readiness = client.get("/api/v1/ingestion/readiness", params={"source_id": SOURCE}).json()
        assert readiness["writes_enabled"] is False
        assert readiness["data_context"] == "local_research"
        assert upload(client).status_code == 503
        assert client.get("/api/v1/records").json() == []


def test_isolated_upload_repeat_and_rejections(tmp_path, monkeypatch):
    source = replace(next(iter(imports.SOURCES.values())), id=SOURCE, source_sha256=hashlib.sha256(PDF).hexdigest())
    monkeypatch.setitem(imports.SOURCES, SOURCE, source)
    url = f"sqlite:///{(tmp_path / 'test.sqlite3').as_posix()}"
    with TestClient(create_app(url, ingestion_mode="local", allow_test_client=True)) as client:
        ready = client.get("/api/v1/ingestion/readiness", params={"source_id": SOURCE}).json()
        assert ready["writes_enabled"] is True
        assert client.get("/api/v1/ingestion/readiness", params={"source_id": "unknown"}).json()["writes_enabled"] is False
        assert upload(client, source_id="unknown").status_code == 400
        assert client.post("/api/v1/imports", data={"source_id": SOURCE, "retrieved_on": "2026-12-03", "district": "Example"},
            files={"review_file": ("review.csv", CSV), "source_pdf": ("source.pdf", PDF)}).status_code == 400
        assert upload(client, pdf=b"wrong").status_code == 400
        first = upload(client)
        assert first.status_code == 201, first.text
        assert first.json()["inserted_count"] == 1
        again = upload(client)
        assert again.status_code == 201
        assert again.json()["id"] == first.json()["id"]
        assert again.json()["already_imported"] is True
        assert len(client.get("/api/v1/imports").json()) == 1
        assert len(client.get("/api/v1/records").json()) == 1
