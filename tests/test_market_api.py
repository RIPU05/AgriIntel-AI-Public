from datetime import date
from decimal import Decimal
import sqlite3
from fastapi.testclient import TestClient

from agriintel.api import create_app
from agriintel.database import initialize, make_engine, session_factory
from agriintel.market_migration import upgrade_market_schema
from agriintel.market_persistence import persist_market_arrivals
from test_market_persistence import _result


def _install(path):
    engine = make_engine(f"sqlite:///{path.as_posix()}")
    initialize(engine)
    upgrade_market_schema(engine)
    with session_factory(engine)() as session:
        persist_market_arrivals(session, result=_result(), retrieved_on=date(2026, 12, 4), authorize_persistence=True, authorize_source_use=True)
    engine.dispose()


def test_market_readiness_and_missing_schema(tmp_path):
    app = create_app(f"sqlite:///{(tmp_path / 'missing-market.sqlite3').as_posix()}", allow_test_client=True)
    with TestClient(app) as client:
        assert client.get("/api/v1/markets/readiness").json()["state"] == "market_schema_not_installed"
        assert client.get("/api/v1/markets/arrivals").status_code == 503


def test_market_api_filters_evidence_statistics_and_totals(tmp_path):
    path = tmp_path / "synthetic-market-api.sqlite3"
    _install(path)
    app = create_app(f"sqlite:///{path.as_posix()}", allow_test_client=True)
    with TestClient(app) as client:
        readiness = client.get("/api/v1/markets/readiness").json()
        assert readiness["state"] == "synthetic_test_dataset"
        rows = client.get("/api/v1/markets/arrivals", params={"district": "DISTRICT 1", "commodity": "wheat"}).json()
        assert len(rows) == 1 and rows[0]["original_numeric_value"] == "1"
        assert rows[0]["original_measurement_unit"] == "In Quintals"
        assert client.get("/api/v1/markets/arrivals", params={"limit": 1, "offset": 1}).json()[0]["id"] == 2
        assert client.get("/api/v1/markets/districts").json()["values"]
        assert client.get("/api/v1/markets/commodities").json()["values"] == ["bajra", "barley", "jowar", "maize", "rice", "total", "wheat"]
        assert client.get("/api/v1/markets/arrivals", params={"category_level": "individual"}).json()
        assert all(row["commodity_aggregation_level"] == "individual" for row in client.get("/api/v1/markets/arrivals", params={"category_level": "individual"}).json())
        assert client.get("/api/v1/markets/arrivals", params={"commodity": "wheat", "category": "rice"}).status_code == 422
        detail = client.get(f"/api/v1/markets/arrivals/{rows[0]['id']}")
        assert detail.status_code == 200 and detail.json()["source_id"] == "synthetic_market_source"
        assert detail.json()["publisher"] == "Fictional Agricultural Evidence Lab"
        assert detail.json()["original_url"].startswith("https://synthetic.invalid/")
        assert client.get(f"/api/v1/markets/arrivals/{rows[0]['id']}/evidence").status_code == 200
        stats = client.get("/api/v1/markets/statistics", params={"commodity": "wheat"}).json()
        assert stats["observation_count"] == 33 and stats["published_total_comparisons"][0]["status"] == "match"
        totals = client.get("/api/v1/markets/published-totals", params={"commodity": "wheat"}).json()
        assert len(totals) == 1 and totals[0]["original_numeric_value"] == "33"
        assert client.get("/api/v1/markets/arrivals/99999").status_code == 404


def test_market_statistics_omits_conflicting_cells(tmp_path):
    path = tmp_path / "synthetic-market-conflict-api.sqlite3"
    _install(path)
    engine = make_engine(f"sqlite:///{path.as_posix()}")
    with session_factory(engine)() as session:
        result = _result()
        changed = result.candidates[0].model_copy(update={"original_numeric_value": "999", "parsed_decimal_value": Decimal("999")})
        persist_market_arrivals(session, result=result.model_copy(update={"candidates": [changed, *result.candidates[1:]]}),
            retrieved_on=date(2026, 12, 4), authorize_persistence=True, authorize_source_use=True, input_sha256="b" * 64)
    engine.dispose()
    app = create_app(f"sqlite:///{path.as_posix()}", allow_test_client=True)
    with TestClient(app) as client:
        stats = client.get("/api/v1/markets/statistics", params={"commodity": "wheat"}).json()
        assert stats["published_total_comparisons"] == []
        assert any("conflicting claims" in limitation for limitation in stats["limitations"])


def test_market_missing_exact_decimal_column_fails_closed(tmp_path):
    path = tmp_path / "synthetic-market-legacy-schema.sqlite3"
    _install(path)
    with sqlite3.connect(path) as connection:
        connection.execute("ALTER TABLE market_arrivals DROP COLUMN parsed_decimal_text")
    with TestClient(create_app(f"sqlite:///{path.as_posix()}", allow_test_client=True)) as client:
        assert client.get("/api/v1/markets/readiness").json()["state"] == "incompatible_schema"
        assert client.get("/api/v1/markets/arrivals").status_code == 503


def test_market_legacy_numeric_row_uses_original_exact_text(tmp_path):
    path = tmp_path / "synthetic-market-exact-fallback.sqlite3"
    _install(path)
    engine = make_engine(f"sqlite:///{path.as_posix()}")
    with session_factory(engine)() as session, session.begin():
        from agriintel import models
        row = session.get(models.MarketArrival, 1)
        row.original_numeric_value = "123456789012345.6789"
        row.parsed_decimal_value = Decimal("123456789012345.6789")
        row.parsed_decimal_text = None
    engine.dispose()
    with TestClient(create_app(f"sqlite:///{path.as_posix()}", allow_test_client=True)) as client:
        row = client.get("/api/v1/markets/arrivals/1").json()
        assert row["parsed_decimal_value"] == "123456789012345.6789"


def test_market_published_totals_do_not_mix_independent_sources(tmp_path):
    path = tmp_path / "synthetic-market-two-sources.sqlite3"
    _install(path)
    engine = make_engine(f"sqlite:///{path.as_posix()}")
    result = _result()
    second = result.model_copy(update={
        "source_id": "synthetic_market_second", "source_sha256": "b" * 64,
        "candidates": [row.model_copy(update={"source_id": "synthetic_market_second", "source_sha256": "b" * 64})
                       for row in result.candidates],
    })
    with session_factory(engine)() as session:
        persist_market_arrivals(session, result=second, retrieved_on=date(2026, 12, 5),
            authorize_persistence=True, authorize_source_use=True)
    engine.dispose()
    with TestClient(create_app(f"sqlite:///{path.as_posix()}", allow_test_client=True)) as client:
        comparisons = client.get("/api/v1/markets/statistics", params={"commodity": "wheat"}).json()["published_total_comparisons"]
        assert len(comparisons) == 2
        assert all(item["status"] == "match" and item["district_sum"] == "33" for item in comparisons)
