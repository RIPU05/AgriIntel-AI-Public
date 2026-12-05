"""Four-domain Ask integration on an isolated, wholly synthetic SQLite file."""

from datetime import date
from decimal import Decimal

from fastapi.testclient import TestClient

from agriintel import models
from agriintel.api import create_app
from agriintel.database import make_engine, session_factory
from agriintel.infrastructure_demo import demo_results
from agriintel.infrastructure_migration import upgrade_infrastructure_schema
from agriintel.infrastructure_persistence import persist_infrastructure_candidates
from agriintel.market_persistence import persist_market_arrivals
from test_crop_api import _install_synthetic_db
from test_market_api import _install as install_synthetic_market
from test_market_persistence import _result as synthetic_market_result
from test_research import _record, synthetic_research_client


def test_unavailable_domains_do_not_claim_a_search(synthetic_research_client):
    readiness = synthetic_research_client.get("/api/v1/ai/research/readiness").json()
    assert "Crop" in " ".join(readiness["limitations"])
    response = synthetic_research_client.post("/api/v1/ai/research/query", json={
        "question": "What crop production observations are available?"}).json()
    assert response["abstained"] is True
    assert response["evidence_references"] == []
    assert response["metrics"] == []
    assert "unavailable" in response["answer_summary"].lower()
    assert "no observations were searched" in response["answer_summary"].lower()


def _populate_four_domain(path):
    _install_synthetic_db(path)
    install_synthetic_market(path)
    engine = make_engine(f"sqlite:///{path.as_posix()}")
    upgrade_infrastructure_schema(engine, authorize_test_use=True)
    with session_factory(engine)() as session:
        for result in demo_results():
            persist_infrastructure_candidates(session, result=result, retrieved_on=date(2026, 12, 4),
                authorize_persistence=True, authorize_source_use=True)
        with session.begin():
            session.add(models.Source(id="synthetic_integrated_fpo", title="Fictional FPO register",
                publisher="Fictional Research Office", original_url="https://synthetic.invalid/fpo",
                publication_date=None, retrieval_date=date(2026, 12, 4), source_sha256="e" * 64,
                reference_period_notes="Fictional historical listing"))
            session.add(_record("synthetic_integrated_fpo", district="Fictional North",
                name="Fictional Cooperative", status="extracted", raw_date="12.Okt.19", normalized_date=None))
    engine.dispose()
    return path


def _four_domain_client(tmp_path):
    path = _populate_four_domain(tmp_path / "synthetic-four-domain-research.sqlite3")
    return TestClient(create_app(f"sqlite:///{path.as_posix()}", allow_test_client=True))


def test_four_domain_queries_keep_evidence_and_values_separate(tmp_path):
    with _four_domain_client(tmp_path) as client:
        readiness = client.get("/api/v1/ai/research/readiness").json()
        assert all(name in readiness["dataset_scope"] for name in ("FPO", "Crop", "Market", "Infrastructure"))
        assert readiness["data_context"] == "synthetic"
        assert all(fragment in readiness["dataset_scope"] for fragment in (
            "FPO: available (1 stored row)", "Crop: available (16 stored rows)",
            "Market: available (238 stored rows)", "Warehouse directory: available (4 stored rows)",
            "Historical cold-storage: available (6 stored rows)",
            "Infrastructure project: available (3 stored rows)"))
        cases = [
            ("Which crop production observations are available?", "crop", "0", "synthetic_crop_api"),
            ("Which historical market arrivals are available?", "market", "1", "synthetic_market_source"),
            ("Which warehouse directory entries are available?", "warehouse", "Synthetic Depot", "synthetic_warehouse_directory"),
            ("Which historical cold-storage statistics are available?", "cold_storage", "123456.7500", "synthetic_cold_storage_statistics"),
            ("Which infrastructure project records are available?", "project", "Fictional", "synthetic_cold_chain_projects"),
        ]
        for question, domain, expected_value, source_id in cases:
            payload = client.post("/api/v1/ai/research/query", json={"question": question, "limit": 25}).json()
            assert payload["response_mode"] == "deterministic_offline"
            assert payload["abstained"] is False
            assert any(ref["domain"] == domain and ref["source_id"] == source_id
                for ref in payload["evidence_references"])
            assert expected_value in " ".join(item["text"] for item in payload["findings"])
        combined = client.post("/api/v1/ai/research/query", json={
            "question": "What crop production and historical market arrivals are recorded?"}).json()
        assert {ref["domain"] for ref in combined["evidence_references"]} == {"crop", "market"}
        assert all("not comparable" in item.lower() or "separate" in item.lower()
            for item in combined["limitations"] if "cross-domain" in item.lower())


def test_unsafe_cross_domain_calculation_abstains(tmp_path):
    with _four_domain_client(tmp_path) as client:
        for question in (
            "Calculate a crop-to-storage ratio and recommend an investment.",
            "How much capacity do the warehouse directory entries have?",
            "What are current market prices?",
        ):
            payload = client.post("/api/v1/ai/research/query", json={"question": question}).json()
            assert payload["abstained"] is True
            assert payload["metrics"] == []
            assert payload["evidence_references"] == []


def test_historical_and_missing_values_are_explicit(tmp_path):
    with _four_domain_client(tmp_path) as client:
        cold = client.post("/api/v1/ai/research/query", json={
            "question": "Which historical cold-storage statistics are available?", "limit": 25}).json()
        findings = " ".join(item["text"] for item in cold["findings"])
        assert "2013-14" in findings
        assert "0" in findings
        assert "unresolved (-)" in findings
        assert "historical" in " ".join(cold["limitations"]).lower()
        warehouse = client.post("/api/v1/ai/research/query", json={
            "question": "Which warehouse directory entries are available?"}).json()
        assert "reference date not reported" in " ".join(item["text"] for item in warehouse["findings"])


def test_conflicting_market_claims_remain_separate_source_rows(tmp_path):
    with _four_domain_client(tmp_path) as client:
        result = synthetic_market_result()
        changed = result.candidates[0].model_copy(update={
            "original_numeric_value": "999.2500", "parsed_decimal_value": Decimal("999.2500")})
        with session_factory(client.app.state.engine)() as session:
            persist_market_arrivals(session, result=result.model_copy(update={"candidates": [changed]}),
                retrieved_on=date(2026, 12, 4), authorize_persistence=True,
                authorize_source_use=True, input_sha256="c" * 64)
        payload = client.post("/api/v1/ai/research/query", json={
            "question": "Which market arrival claims conflict?", "district": "DISTRICT 1"}).json()
        findings = " ".join(item["text"] for item in payload["findings"])
        assert " 1 In Quintals" in findings
        assert "999.2500 In Quintals" in findings
        assert all(reference["domain"] == "market" for reference in payload["evidence_references"])
        assert payload["metrics"][0]["note"].startswith("Stored claims")
