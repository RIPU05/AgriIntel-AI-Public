"""Synthetic-only reporting and export tests."""
import hashlib
import io
from dataclasses import replace

from fastapi.testclient import TestClient
from openpyxl import load_workbook

from agriintel import imports
from agriintel.api import create_app
from agriintel import reporting
from agriintel.reporting import safe_cell

PDF = b"%PDF-1.4\nsynthetic report source\n"
CSV = ("page_number,row_number,state,district,fpo_name,registration_date,source_excerpt\n"
       "1,1,Test State,Alpha,=SUM(1+1),12.Okt.19,synthetic excerpt\n"
       "1,2,Test State,Beta,Synthetic B,2020-01-02,synthetic excerpt\n"
       "1,3,Test State,Alpha,=SUM(1+1),2021-01-01,synthetic conflict excerpt\n")
SOURCE = "synthetic_report_source"


def test_spreadsheet_text_sanitization():
    assert safe_cell(" =1+1") == "' =1+1"
    assert safe_cell("+SUM(1,2)") == "'+SUM(1,2)"
    assert safe_cell("-1+2") == "'-1+2"
    assert safe_cell("@cmd") == "'@cmd"
    assert safe_cell("https://example.invalid") == "'https://example.invalid"
    assert safe_cell("name\x00\x1f") == "name"


def test_summary_and_guarded_exports(tmp_path, monkeypatch):
    source = replace(next(iter(imports.SOURCES.values())), id=SOURCE,
        source_sha256=hashlib.sha256(PDF).hexdigest(), title="Synthetic report source")
    monkeypatch.setitem(imports.SOURCES, SOURCE, source)
    url = f"sqlite:///{(tmp_path / 'report.sqlite3').as_posix()}"
    with TestClient(create_app(url, ingestion_mode="local", allow_test_client=True)) as client:
        assert client.post("/api/v1/imports", data={"source_id": SOURCE, "retrieved_on": "2026-12-03"},
            files={"review_file": ("review.csv", CSV), "source_pdf": ("source.pdf", PDF)}).status_code == 201
        summary = client.get("/api/v1/reports/summary").json()
        assert summary["record_rows"] == 3
        assert summary["unresolved_registration_dates"] == 1
        assert summary["district_counts"] == {"Alpha": 2, "Beta": 1}
        assert summary["possible_duplicate_rows"] == 2
        assert summary["review_status_counts"] == {"needs_review": 2, "extracted": 1}
        assert client.get("/api/v1/reports/summary", params={"district": "Alpha"}).json()["record_rows"] == 2
        assert client.get("/api/v1/reports/summary", params={"review_status": "needs_review"}).json()["record_rows"] == 2
        assert client.get("/api/v1/reports/summary", params={"search": "Synthetic B"}).json()["record_rows"] == 1
        assert client.get("/api/v1/reports/summary", params={"search": "absent"}).json()["record_rows"] == 0
        assert client.get("/api/v1/reports/readiness").json()["enabled"] is False
        assert client.post("/api/v1/reports/export", json={"format": "csv", "confirmed": True}).status_code == 503

    with TestClient(create_app(url, export_mode="local", review_mode="local", allow_test_client=True)) as client:
        assert client.get("/api/v1/reports/readiness").json()["enabled"] is True
        assert client.post("/api/v1/reports/export", json={"format": "csv", "confirmed": False}).status_code == 422
        assert client.post("/api/v1/reports/export", json={"format": "csv", "confirmed": True, "district": "Unknown"}).status_code == 404
        assert client.post("/api/v1/reports/export", json={"format": "csv", "confirmed": True, "review_status": "invented"}).status_code == 422
        csv_response = client.post("/api/v1/reports/export", json={"format": "csv", "confirmed": True, "district": "Alpha"})
        assert csv_response.status_code == 200
        assert csv_response.headers["content-type"].startswith("text/csv")
        assert "'=SUM(1+1)" in csv_response.text
        assert "12.Okt.19" in csv_response.text
        assert "synthetic excerpt" not in csv_response.text
        xlsx = client.post("/api/v1/reports/export", json={"format": "xlsx", "confirmed": True})
        assert xlsx.status_code == 200
        workbook = load_workbook(io.BytesIO(xlsx.content), data_only=False)
        assert workbook.sheetnames == ["Research Summary", "FPO Records", "Source Register", "Evidence Register", "Review Queue", "Audit History", "Data Dictionary"]
        assert workbook["FPO Records"]["C2"].data_type == "s"
        assert workbook["FPO Records"]["C2"].value.startswith("'=")
        assert workbook["FPO Records"]["F3"].number_format == "yyyy-mm-dd"
        assert workbook["Source Register"]["D2"].hyperlink is None
        assert workbook["Source Register"]["D2"].value.startswith("'https://")
        assert workbook["Source Register"]["H2"].value == hashlib.sha256(PDF).hexdigest()
        assert [row[7] for row in list(workbook["FPO Records"].values)[1:]] == ["Yes", "No", "Yes"]
        assert workbook["Audit History"]["A2"].value == "No review events recorded"
        workbook.close()
        record = client.get("/api/v1/records", params={"search": "Synthetic B"}).json()[0]
        decision = client.post(f"/api/v1/records/{record['id']}/review", json={
            "action": "request_review", "reviewer": "Synthetic reviewer",
            "reason": "Synthetic report audit test only", "evidence_checked": False,
            "expected_status": record["review_status"], "expected_updated_at": record["updated_at"]})
        assert decision.status_code == 200, decision.text
        with_event = client.post("/api/v1/reports/export", json={"format": "xlsx", "confirmed": True})
        with_event_book = load_workbook(io.BytesIO(with_event.content), read_only=True)
        assert with_event_book["Audit History"]["C2"].value == "request_review"
        assert with_event_book["Audit History"]["F2"].value == "Synthetic reviewer"
        with_event_book.close()
        monkeypatch.setattr(reporting, "MAX_EXPORT_ROWS", 1)
        assert client.get("/api/v1/reports/summary").status_code == 413
        assert client.post("/api/v1/reports/export", json={"format": "xlsx", "confirmed": True}).status_code == 413
