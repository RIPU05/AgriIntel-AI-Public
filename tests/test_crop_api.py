from datetime import date
from decimal import Decimal

from fastapi.testclient import TestClient

from agriintel import models
from agriintel.api import create_app
from agriintel.database import initialize, make_engine, session_factory, upgrade_crop_schema


def _install_synthetic_db(path):
    engine = make_engine(f"sqlite:///{path.as_posix()}")
    initialize(engine)
    upgrade_crop_schema(engine)
    with session_factory(engine)() as session:
        source = models.Source(id="synthetic_crop_api", title="Synthetic crop fixture", publisher="Synthetic publisher",
            original_url="https://example.invalid/synthetic", publication_date=None, retrieval_date=date(2026, 12, 4),
            source_sha256="f" * 64, reference_period_notes="Synthetic only")
        session.add(source)
        session.flush()
        rows = [
            ("Alpha", "rice", "100", "2022-23", "district"),
            ("Beta", "rice", "0", "2022-23", "district"),
            ("Alpha", "total", "100", "2022-23", "district"),
            ("Alpha", "rice", "101.1250", "2023-24", "district"),
            ("RAJ. STATE", "rice", "100", "2022-23", "state_total"),
            ("Gamma", "jowar", "-", "2022-23", "district"),
            *[(f"District {index}", "rice", str(index), "2023-24", "district") for index in range(1, 11)],
        ]
        for index, (district, crop, value, period, row_type) in enumerate(rows, start=1):
            parsed = None if value == "-" else Decimal(value)
            session.add(models.CropStatistic(source_id=source.id, state="Synthetic State",
                original_district_name=district, normalized_district_name=district,
                original_crop_name=crop.upper(), normalized_crop_name=crop, season="KHARIF",
                statistical_measure="production", reference_period=period,
                original_numeric_value=value, parsed_numeric_value=parsed, original_unit="M.T.",
                normalized_unit="metric_tonne", physical_pdf_page=10, printed_page=5,
                table_identifier="synthetic_table", table_title="Synthetic table",
                row_locator=f"synthetic row {index}", column_locator=f"synthetic column {crop}",
                row_type=row_type, raw_values={"synthetic": True, "value": value}, quality_issues=["missing_or_unresolved_numeric_value"] if parsed is None else [],
                review_status="needs_review" if parsed is None else "extracted", claim_sha256=f"{index:064d}"))
        session.commit()
    engine.dispose()


def test_crop_readiness_reports_missing_schema(tmp_path):
    app = create_app(f"sqlite:///{(tmp_path / 'missing.sqlite3').as_posix()}", allow_test_client=True)
    with TestClient(app) as client:
        response = client.get("/api/v1/crops/readiness")
        assert response.status_code == 200
        assert response.json()["state"] == "crop_schema_not_installed"
        assert client.get("/api/v1/crops/observations").status_code == 503


def test_crop_api_filters_evidence_and_aggregation(tmp_path):
    path = tmp_path / "synthetic-crop-api.sqlite3"
    _install_synthetic_db(path)
    app = create_app(f"sqlite:///{path.as_posix()}", allow_test_client=True)
    with TestClient(app) as client:
        readiness = client.get("/api/v1/crops/readiness").json()
        assert readiness["state"] == "synthetic_test_dataset"
        rows = client.get("/api/v1/crops/observations", params={"crop": "rice", "reference_period": "2022-23"}).json()
        assert [row["original_district_name"] for row in rows] == ["Alpha", "Beta"]
        assert rows[1]["original_numeric_value"] == "0"
        assert rows[1]["parsed_numeric_value"] == "0.0000"
        assert client.get("/api/v1/crops/observations", params={"crop": "rice", "limit": 1, "offset": 1}).json()[0]["id"] == rows[1]["id"]
        assert "Gamma" in client.get("/api/v1/crops/districts").json()["values"]
        assert client.get("/api/v1/crops/categories").json()["values"] == ["jowar", "rice", "total"]
        individual = client.get("/api/v1/crops/observations", params={"category_level": "individual"}).json()
        assert all(row["normalized_crop_name"] != "total" for row in individual)
        detail = client.get(f"/api/v1/crops/observations/{rows[0]['id']}")
        assert detail.status_code == 200 and detail.json()["source_sha256"] == "f" * 64
        assert client.get(f"/api/v1/crops/observations/{rows[0]['id']}/evidence").status_code == 200
        assert client.get("/api/v1/crops/observations/9999").status_code == 404
        assert client.get("/api/v1/crops/statistics", params={"crop": "rice", "reference_period": "2022-23"}).json()["total"] == "100.0000"
        totals = client.get("/api/v1/crops/published-totals", params={"crop": "rice"}).json()
        assert len(totals) == 1 and totals[0]["row_locator"] == "synthetic row 5"
        assert client.get("/api/v1/crops/observations", params={"category": "rice", "category_level": "combined"}).status_code == 422


def test_crop_exact_decimal_and_incompatible_claims_are_not_summed(tmp_path):
    path = tmp_path / "synthetic-crop-precision.sqlite3"
    _install_synthetic_db(path)
    engine = make_engine(f"sqlite:///{path.as_posix()}")
    with session_factory(engine)() as session, session.begin():
        row = session.get(models.CropStatistic, 1)
        row.original_numeric_value = "123456789012345.6789"
        row.parsed_numeric_value = Decimal("123456789012345.6789")
    engine.dispose()
    with TestClient(create_app(f"sqlite:///{path.as_posix()}", allow_test_client=True)) as client:
        observation = client.get("/api/v1/crops/observations/1").json()
        assert observation["parsed_numeric_value"] == "123456789012345.6789"
        exact = client.get("/api/v1/crops/statistics", params={"crop": "rice", "reference_period": "2022-23"}).json()
        assert exact["total"] == "123456789012345.6789"
        mixed = client.get("/api/v1/crops/statistics", params={"crop": "rice"}).json()
        assert mixed["total"] is None
        assert any("period" in item.lower() for item in mixed["limitations"])


def test_crop_conflicting_source_cell_is_not_aggregated(tmp_path):
    path = tmp_path / "synthetic-crop-conflict.sqlite3"
    _install_synthetic_db(path)
    engine = make_engine(f"sqlite:///{path.as_posix()}")
    with session_factory(engine)() as session, session.begin():
        original = session.get(models.CropStatistic, 1)
        copy = models.CropStatistic(**{column.name: getattr(original, column.name) for column in models.CropStatistic.__table__.columns if column.name not in {"id", "claim_sha256", "created_at"}})
        copy.claim_sha256 = "c" * 64
        copy.original_numeric_value = "999"
        copy.parsed_numeric_value = Decimal("999")
        session.add(copy)
    engine.dispose()
    with TestClient(create_app(f"sqlite:///{path.as_posix()}", allow_test_client=True)) as client:
        result = client.get("/api/v1/crops/statistics", params={"crop": "rice", "reference_period": "2022-23"}).json()
        assert result["total"] is None
        assert any("conflict" in item.lower() for item in result["limitations"])
