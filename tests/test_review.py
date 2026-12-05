"""Synthetic-only review and upgrade tests."""

import hashlib
import sqlite3
from dataclasses import replace

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event, text

from agriintel import imports, models
from agriintel.api import create_app
from agriintel.database import make_engine, needs_review_upgrade, session_factory, upgrade_review_schema


PDF = b"%PDF-1.4\nsynthetic review source\n"
CSV = ("page_number,row_number,state,district,fpo_name,registration_date,source_excerpt\n"
       "1,1,Test State,Alpha,Synthetic A,2020-01-02,Evidence for synthetic A\n"
       "1,2,Test State,Beta,Synthetic B,,Evidence for synthetic B\n")
SOURCE_ID = "synthetic_review_source"


@pytest.fixture
def client(tmp_path, monkeypatch):
    source = replace(next(iter(imports.SOURCES.values())), id=SOURCE_ID,
        source_sha256=hashlib.sha256(PDF).hexdigest(), title="Synthetic review source")
    monkeypatch.setitem(imports.SOURCES, SOURCE_ID, source)
    app = create_app(f"sqlite:///{(tmp_path / 'review.sqlite3').as_posix()}",
        review_mode="local", ingestion_mode="local", allow_test_client=True)
    with TestClient(app) as test_client:
        result = upload(test_client)
        assert result.status_code == 201, result.text
        yield test_client


def upload(client, csv=CSV):
    return client.post("/api/v1/imports", data={"source_id": SOURCE_ID, "retrieved_on": "2026-12-02"},
        files={"review_file": ("review.csv", csv), "source_pdf": ("source.pdf", PDF)})


def decision(client, record_id, action, **overrides):
    record = client.get(f"/api/v1/records/{record_id}").json()
    body = {"action": action, "reviewer": "Synthetic Reviewer", "reason": "Checked synthetic evidence",
            "evidence_checked": True, "expected_status": record["review_status"],
            "expected_updated_at": record["updated_at"]}
    body.update(overrides)
    return client.post(f"/api/v1/records/{record_id}/review", json=body)


def test_queue_filters_evidence_and_missing_record(client):
    records = client.get("/api/v1/records").json()
    queue = client.get("/api/v1/review/queue").json()
    assert len(queue) == 2
    assert [row["id"] for row in queue] == [row["id"] for row in records]
    assert queue[1]["review_reason"] == "Registration date not reported in input"
    assert len(client.get("/api/v1/review/queue", params={"district": "Beta"}).json()) == 1
    assert len(client.get("/api/v1/review/queue", params={"review_status": "needs_review"}).json()) == 1
    assert client.get("/api/v1/review/queue", params={"limit": 1, "offset": 1}).json()[0]["id"] == records[1]["id"]
    evidence = client.get(f"/api/v1/records/{records[0]['id']}/evidence").json()
    assert evidence["source"]["title"] == "Synthetic review source"
    assert evidence["source"]["publisher"]
    assert evidence["source"]["original_url"].startswith("https://")
    assert evidence["source"]["source_sha256"] == hashlib.sha256(PDF).hexdigest()
    assert evidence["record"]["evidence_page"] == "1"
    assert evidence["record"]["raw_values"]["fpo_name"] == "Synthetic A"
    assert client.get("/api/v1/records/999/evidence").status_code == 404
    assert client.get("/api/v1/records/999/history").status_code == 404


def test_valid_transitions_history_correction_and_fresh_approval(client):
    record_id = client.get("/api/v1/records").json()[0]["id"]
    assert decision(client, record_id, "request_review").json()["record"]["review_status"] == "needs_review"
    approved = decision(client, record_id, "approve").json()
    assert approved["record"]["review_status"] == "human_verified"
    assert approved["event"]["evidence_checked"] is True
    assert client.get("/api/v1/review/queue").json()[0]["id"] != record_id
    corrected = decision(client, record_id, "correct", corrections={"normalized_fpo_name": "Corrected Synthetic A"}).json()
    assert corrected["record"]["review_status"] == "needs_review"
    assert corrected["record"]["raw_fpo_name"] == "Synthetic A"
    assert corrected["record"]["raw_values"]["fpo_name"] == "Synthetic A"
    assert corrected["event"]["previous_status"] == "human_verified"
    assert corrected["event"]["previous_values"]["normalized_fpo_name"] == "Synthetic A"
    assert corrected["event"]["corrected_values"]["normalized_fpo_name"] == "Corrected Synthetic A"
    assert decision(client, record_id, "approve").json()["record"]["review_status"] == "human_verified"
    events = client.get(f"/api/v1/records/{record_id}/history").json()
    assert [item["review_decision"] for item in events] == ["request_review", "approve", "correct", "approve"]
    assert [item["id"] for item in events] == sorted(item["id"] for item in events)
    assert client.get("/api/v1/statistics").json()["review_status_counts"] == {"human_verified": 1, "needs_review": 1}


def test_invalid_transitions_missing_inputs_and_evidence(client):
    record_id = client.get("/api/v1/records").json()[0]["id"]
    assert decision(client, record_id, "approve", evidence_checked=False).status_code == 422
    assert decision(client, record_id, "approve", reviewer="  ").status_code == 422
    assert decision(client, record_id, "approve", reason=" ").status_code == 422
    assert decision(client, record_id, "approve", reason="brief").status_code == 422
    assert decision(client, record_id, "approve", expected_updated_at=None).status_code == 422
    assert decision(client, record_id, "approve", unexpected_field="ignored").status_code == 422
    assert decision(client, record_id, "correct").status_code == 422
    assert decision(client, record_id, "correct", corrections={"normalized_fpo_name": None}).status_code == 200
    assert decision(client, record_id, "approve").status_code == 409
    assert decision(client, record_id, "approve", corrections={"district": "Alpha"}).status_code == 422
    assert len(client.get(f"/api/v1/records/{record_id}/history").json()) == 1


def test_approval_requires_complete_evidence(client):
    record_id = client.get("/api/v1/records").json()[0]["id"]
    with session_factory(client.app.state.engine)() as session:
        with session.begin():
            session.get(models.FpoRecord, record_id).source_excerpt = None
    assert decision(client, record_id, "approve").status_code == 409
    assert client.get(f"/api/v1/records/{record_id}/history").json() == []


def test_rejection_preserves_evidence_and_can_be_corrected(client):
    record_id = client.get("/api/v1/records").json()[0]["id"]
    before = client.get(f"/api/v1/records/{record_id}/evidence").json()
    assert decision(client, record_id, "reject", reason="Synthetic evidence rejected").json()["record"]["review_status"] == "rejected"
    assert decision(client, record_id, "approve").status_code == 409
    after = client.get(f"/api/v1/records/{record_id}/evidence").json()
    assert before["record"]["raw_values"] == after["record"]["raw_values"]
    assert before["source"] == after["source"]
    assert client.get("/api/v1/statistics").json()["review_status_counts"]["rejected"] == 1
    assert decision(client, record_id, "correct", corrections={"district": "Alpha"}).json()["record"]["review_status"] == "needs_review"


def test_conflict_flags_both_claims_and_requires_resolution(client):
    altered = CSV.replace("Synthetic A,2020-01-02", "Synthetic A,2021-01-02")
    assert upload(client, altered).status_code == 201
    candidates = client.get("/api/v1/records", params={"district": "Alpha"}).json()
    assert len(candidates) == 2
    assert all(row["duplicate_flag"] and row["review_status"] == "needs_review" for row in candidates)
    assert all("conflicting claim" in " ".join(row["review_notes"]) for row in candidates)
    assert decision(client, candidates[0]["id"], "approve").status_code == 409
    resolved = decision(client, candidates[0]["id"], "resolve_duplicate",
        reason="Reviewed both synthetic rows as independent claims").json()
    assert resolved["record"]["duplicate_flag"] is False
    assert decision(client, candidates[0]["id"], "approve").status_code == 200
    assert client.get(f"/api/v1/records/{candidates[1]['id']}").json()["duplicate_flag"] is True


def test_new_conflict_invalidates_prior_approval(client):
    record_id = client.get("/api/v1/records").json()[0]["id"]
    assert decision(client, record_id, "approve").status_code == 200
    altered = CSV.replace("Synthetic A,2020-01-02", "Synthetic A,2021-01-02")
    assert upload(client, altered).status_code == 201
    updated = client.get(f"/api/v1/records/{record_id}").json()
    assert updated["review_status"] == "needs_review"
    assert updated["duplicate_flag"] is True
    events = client.get(f"/api/v1/records/{record_id}/history").json()
    assert events[-1]["reviewer"] == "system:import"
    assert events[-1]["previous_status"] == "human_verified"
    assert events[-1]["new_status"] == "needs_review"


def test_review_transaction_rollback(client):
    record_id = client.get("/api/v1/records").json()[0]["id"]

    def fail_event(*_):
        raise RuntimeError("synthetic event failure")

    event.listen(models.VerificationEvent, "before_insert", fail_event)
    try:
        with pytest.raises(RuntimeError, match="synthetic event failure"):
            decision(client, record_id, "correct", corrections={"district": "Changed"})
    finally:
        event.remove(models.VerificationEvent, "before_insert", fail_event)
    assert client.get(f"/api/v1/records/{record_id}").json()["district"] == "Alpha"
    assert client.get(f"/api/v1/records/{record_id}/history").json() == []


def test_repeated_correction_is_rejected_as_stale(client):
    record = client.get("/api/v1/records").json()[0]
    body = {"action": "correct", "reviewer": "Synthetic Reviewer",
            "reason": "Checked synthetic correction", "evidence_checked": True,
            "corrections": {"normalized_fpo_name": "Corrected Synthetic A"},
            "expected_status": record["review_status"],
            "expected_updated_at": record["updated_at"]}
    path = f"/api/v1/records/{record['id']}/review"
    assert client.post(path, json=body).status_code == 200
    assert client.post(path, json=body).status_code == 409
    assert len(client.get(f"/api/v1/records/{record['id']}/history").json()) == 1


def test_explicit_upgrade_preserves_legacy_rows(tmp_path, monkeypatch):
    source = replace(next(iter(imports.SOURCES.values())), id=SOURCE_ID,
        source_sha256=hashlib.sha256(PDF).hexdigest(), title="Synthetic review source")
    monkeypatch.setitem(imports.SOURCES, SOURCE_ID, source)
    path = tmp_path / "legacy.sqlite3"
    url = f"sqlite:///{path.as_posix()}"
    with TestClient(create_app(url, ingestion_mode="local", allow_test_client=True)) as old_client:
        assert upload(old_client).status_code == 201
    with sqlite3.connect(path) as connection:
        connection.execute("PRAGMA foreign_keys=OFF")
        connection.execute("DROP TRIGGER require_review_event_insert")
        connection.execute("DROP TRIGGER require_review_event_update")
        ddl = connection.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='fpo_records'").fetchone()[0]
        ddl = ddl.replace("CREATE TABLE fpo_records", "CREATE TABLE fpo_records_old", 1)
        ddl = ddl.rstrip().removesuffix(")") + ", CONSTRAINT no_unreviewed_verification CHECK (review_status != 'human_verified'))"
        connection.execute(ddl)
        connection.execute("INSERT INTO fpo_records_old SELECT * FROM fpo_records")
        connection.execute("DROP TABLE fpo_records")
        connection.execute("ALTER TABLE fpo_records_old RENAME TO fpo_records")
        for column in ("previous_values", "corrected_values", "evidence_checked"):
            connection.execute(f"ALTER TABLE verification_events DROP COLUMN {column}")
        connection.execute("""INSERT INTO verification_events
            (record_id, reviewer, review_decision, reason, previous_status, new_status, timestamp)
            VALUES (1, 'Synthetic Legacy Reviewer', 'request_review', 'Synthetic legacy note',
                    'extracted', 'needs_review', '2026-12-02 00:00:00')""")
        connection.commit()
    with TestClient(create_app(url, allow_test_client=True)) as legacy_reader:
        readiness = legacy_reader.get("/api/v1/review/readiness").json()
        assert readiness["state"] == "migration_required"
        assert readiness["writes_enabled"] is False
        assert len(legacy_reader.get("/api/v1/review/queue").json()) == 2
        legacy_events = legacy_reader.get("/api/v1/records/1/history").json()
        assert len(legacy_events) == 1
        assert legacy_events[0]["previous_values"] is None
        assert decision(legacy_reader, 1, "approve").status_code == 503
    engine = make_engine(url)
    assert needs_review_upgrade(engine)
    backup = upgrade_review_schema(engine)
    assert backup and backup.exists()
    assert not needs_review_upgrade(engine)
    assert upgrade_review_schema(engine) is None
    with engine.connect() as connection:
        assert connection.exec_driver_sql("SELECT COUNT(*) FROM fpo_records").scalar() == 2
        assert connection.exec_driver_sql("SELECT COUNT(*) FROM sources").scalar() == 1
        assert connection.exec_driver_sql("SELECT COUNT(*) FROM import_runs").scalar() == 1
        assert connection.exec_driver_sql("PRAGMA foreign_key_check").all() == []
    engine.dispose()
    with TestClient(create_app(url, review_mode="local", allow_test_client=True)) as upgraded:
        record_id = upgraded.get("/api/v1/records").json()[0]["id"]
        assert decision(upgraded, record_id, "approve").status_code == 200
        events = upgraded.get(f"/api/v1/records/{record_id}/history").json()
        assert len(events) == 2
        assert events[0]["reason"] == "Synthetic legacy note"
        assert events[-1]["new_status"] == "human_verified"
