"""Read-only infrastructure research routes backed by the installed schema."""

from fastapi import Depends, HTTPException, Query
from sqlalchemy import func, select

from . import models, schemas
from .database import infrastructure_schema_installed

_STATUSES = {"extracted", "needs_review", "human_verified", "rejected"}


def register_infrastructure_routes(app, *, engine, session_factory):
    def session_dependency():
        with session_factory() as session:
            yield session

    def available():
        if not infrastructure_schema_installed(engine):
            raise HTTPException(503, "Infrastructure schema unavailable; run the explicit migration against an approved synthetic target")

    def source_data(row):
        return {"source_id": row.source_id, "source_title": row.source.title,
            "publisher": row.source.publisher, "original_url": row.source.original_url,
            "source_sha256": row.source_sha256}

    def warehouse_data(row):
        return {"id": row.id, **source_data(row), **{key: getattr(row, key) for key in (
            "source_row_number", "original_warehouse_location", "normalized_warehouse_location",
            "original_district_label", "normalized_district_label", "state", "facility_classification",
            "reference_date", "physical_pdf_page", "printed_page", "evidence_locator",
            "extraction_warnings", "quality_issues", "review_status")}}

    def cold_storage_data(row):
        return {"id": row.id, **source_data(row), "reference_period": row.reference_period,
            "state": row.state, "district": row.district,
            "geographic_aggregation_level": row.geographic_aggregation_level,
            "facility_category": row.facility_category, "statistical_measure": row.statistical_measure,
            "original_numeric_value": row.original_numeric_value,
            "parsed_decimal_value": row.parsed_decimal_text,
            "original_measurement_unit": row.original_measurement_unit,
            "normalized_measurement_unit": row.normalized_measurement_unit,
            "statistical_category_level": row.statistical_category_level,
            "physical_pdf_page": row.physical_pdf_page, "printed_page": row.printed_page,
            "table_section_locator": row.table_section_locator, "row_locator": row.row_locator,
            "column_locator": row.column_locator, "extraction_warnings": row.extraction_warnings,
            "quality_issues": row.quality_issues, "review_status": row.review_status}

    def project_data(row):
        return {"id": row.id, **source_data(row), "original_project_name": row.original_project_name,
            "official_project_identifier": row.official_project_identifier,
            "original_district_label": row.original_district_label,
            "normalized_district_label": row.normalized_district_label, "state": row.state,
            "original_project_category": row.original_project_category, "reference_date": row.reference_date,
            "original_project_cost": row.original_project_cost, "parsed_project_cost": row.parsed_project_cost_text,
            "original_revised_grant": row.original_revised_grant, "parsed_revised_grant": row.parsed_revised_grant_text,
            "original_monetary_unit": row.original_monetary_unit, "normalized_monetary_unit": row.normalized_monetary_unit,
            "original_reported_status": row.original_reported_status,
            "normalized_project_status": row.normalized_project_status,
            "physical_pdf_page": row.physical_pdf_page, "printed_page": row.printed_page,
            "row_locator": row.row_locator, "extraction_warnings": row.extraction_warnings,
            "quality_issues": row.quality_issues, "review_status": row.review_status}

    def status_filter(column, value):
        if value and value not in _STATUSES:
            raise HTTPException(422, "Invalid review status")
        return column == value if value else None

    @app.get("/api/v1/infrastructure/readiness", response_model=schemas.InfrastructureReadiness)
    def infrastructure_readiness():
        if not infrastructure_schema_installed(engine):
            return {"state": "infrastructure_schema_not_installed", "schema_installed": False,
                "observation_count": 0, "data_context": "none", "writes_enabled": False,
                "prerequisites": ["Run the explicit infrastructure migration against an approved synthetic target"]}
        with engine.connect() as connection:
            counts = [connection.exec_driver_sql(f"SELECT COUNT(*) FROM {table}").scalar() for table in (
                "infrastructure_warehouses", "infrastructure_cold_storage_statistics", "infrastructure_projects")]
        total = sum(counts)
        if not total:
            return {"state": "empty", "schema_installed": True, "observation_count": 0, "data_context": "none", "writes_enabled": False, "prerequisites": ["Approved infrastructure dataset is required"]}
        return {"state": "synthetic_test_dataset", "schema_installed": True, "observation_count": total, "data_context": "synthetic", "writes_enabled": False, "prerequisites": []}

    @app.get("/api/v1/infrastructure/warehouses", response_model=list[schemas.InfrastructureWarehouseOut])
    def warehouses(district: str | None = Query(None, max_length=200), location: str | None = Query(None, max_length=300), category: str | None = Query(None, max_length=50), source_id: str | None = Query(None, max_length=100), reference_date: str | None = Query(None, max_length=30), review_status: str | None = Query(None, max_length=30), limit: int = Query(50, ge=1, le=100), offset: int = Query(0, ge=0), session=Depends(session_dependency)):
        available(); query = select(models.InfrastructureWarehouse).order_by(models.InfrastructureWarehouse.id)
        for column, value in ((models.InfrastructureWarehouse.normalized_district_label, district), (models.InfrastructureWarehouse.normalized_warehouse_location, location), (models.InfrastructureWarehouse.facility_classification, category), (models.InfrastructureWarehouse.source_id, source_id), (models.InfrastructureWarehouse.reference_date, reference_date), (models.InfrastructureWarehouse.review_status, review_status)):
            if value:
                if column is models.InfrastructureWarehouse.review_status: status_filter(column, value)
                query = query.where(column == value)
        return [warehouse_data(row) for row in session.scalars(query.offset(offset).limit(limit)).all()]

    @app.get("/api/v1/infrastructure/warehouses/{record_id}", response_model=schemas.InfrastructureWarehouseOut)
    def warehouse_detail(record_id: int, session=Depends(session_dependency)):
        available(); row = session.get(models.InfrastructureWarehouse, record_id)
        if row is None: raise HTTPException(404, "Infrastructure warehouse observation not found")
        return warehouse_data(row)

    @app.get("/api/v1/infrastructure/warehouses/{record_id}/evidence", response_model=schemas.InfrastructureWarehouseOut)
    def warehouse_evidence(record_id: int, session=Depends(session_dependency)):
        return warehouse_detail(record_id, session)

    @app.get("/api/v1/infrastructure/cold-storage", response_model=list[schemas.InfrastructureColdStorageOut])
    def cold_storage(state: str | None = Query(None, max_length=100), district: str | None = Query(None, max_length=200), category: str | None = Query(None, max_length=100), measure: str | None = Query(None, max_length=50), reference_period: str | None = Query(None, max_length=50), unit: str | None = Query(None, max_length=50), geography: str | None = Query(None, max_length=30), source_id: str | None = Query(None, max_length=100), review_status: str | None = Query(None, max_length=30), limit: int = Query(50, ge=1, le=100), offset: int = Query(0, ge=0), session=Depends(session_dependency)):
        available(); query = select(models.InfrastructureColdStorageStatistic).order_by(models.InfrastructureColdStorageStatistic.id)
        values = ((models.InfrastructureColdStorageStatistic.state, state), (models.InfrastructureColdStorageStatistic.district, district), (models.InfrastructureColdStorageStatistic.facility_category, category), (models.InfrastructureColdStorageStatistic.statistical_measure, measure), (models.InfrastructureColdStorageStatistic.reference_period, reference_period), (models.InfrastructureColdStorageStatistic.normalized_measurement_unit, unit), (models.InfrastructureColdStorageStatistic.geographic_aggregation_level, geography), (models.InfrastructureColdStorageStatistic.source_id, source_id), (models.InfrastructureColdStorageStatistic.review_status, review_status))
        for column, value in values:
            if value:
                if column is models.InfrastructureColdStorageStatistic.review_status: status_filter(column, value)
                query = query.where(column == value)
        return [cold_storage_data(row) for row in session.scalars(query.offset(offset).limit(limit)).all()]

    @app.get("/api/v1/infrastructure/cold-storage/{record_id}", response_model=schemas.InfrastructureColdStorageOut)
    def cold_storage_detail(record_id: int, session=Depends(session_dependency)):
        available(); row = session.get(models.InfrastructureColdStorageStatistic, record_id)
        if row is None: raise HTTPException(404, "Cold-storage observation not found")
        return cold_storage_data(row)

    @app.get("/api/v1/infrastructure/cold-storage/{record_id}/evidence", response_model=schemas.InfrastructureColdStorageOut)
    def cold_storage_evidence(record_id: int, session=Depends(session_dependency)):
        return cold_storage_detail(record_id, session)

    @app.get("/api/v1/infrastructure/projects", response_model=list[schemas.InfrastructureProjectOut])
    def projects(district: str | None = Query(None, max_length=200), category: str | None = Query(None, max_length=100), project_status: str | None = Query(None, max_length=50), reference_date: str | None = Query(None, max_length=30), source_id: str | None = Query(None, max_length=100), review_status: str | None = Query(None, max_length=30), limit: int = Query(50, ge=1, le=100), offset: int = Query(0, ge=0), session=Depends(session_dependency)):
        available(); query = select(models.InfrastructureProject).order_by(models.InfrastructureProject.id)
        values = ((models.InfrastructureProject.normalized_district_label, district), (models.InfrastructureProject.original_project_category, category), (models.InfrastructureProject.normalized_project_status, project_status), (models.InfrastructureProject.reference_date, reference_date), (models.InfrastructureProject.source_id, source_id), (models.InfrastructureProject.review_status, review_status))
        for column, value in values:
            if value:
                if column is models.InfrastructureProject.review_status: status_filter(column, value)
                query = query.where(column == value)
        return [project_data(row) for row in session.scalars(query.offset(offset).limit(limit)).all()]

    @app.get("/api/v1/infrastructure/projects/{record_id}", response_model=schemas.InfrastructureProjectOut)
    def project_detail(record_id: int, session=Depends(session_dependency)):
        available(); row = session.get(models.InfrastructureProject, record_id)
        if row is None: raise HTTPException(404, "Infrastructure project observation not found")
        return project_data(row)

    @app.get("/api/v1/infrastructure/projects/{record_id}/evidence", response_model=schemas.InfrastructureProjectOut)
    def project_evidence(record_id: int, session=Depends(session_dependency)):
        return project_detail(record_id, session)

    @app.get("/api/v1/infrastructure/districts", response_model=schemas.InfrastructureCoverageOut)
    def districts(session=Depends(session_dependency)):
        available()
        values = set(session.scalars(select(models.InfrastructureWarehouse.normalized_district_label).where(models.InfrastructureWarehouse.normalized_district_label.is_not(None))).all())
        values.update(session.scalars(select(models.InfrastructureProject.normalized_district_label).where(models.InfrastructureProject.normalized_district_label.is_not(None))).all())
        return {"values": sorted(values)}

    @app.get("/api/v1/infrastructure/categories", response_model=schemas.InfrastructureCoverageOut)
    def categories(session=Depends(session_dependency)):
        available(); values = set(session.scalars(select(models.InfrastructureWarehouse.facility_classification)).all())
        values.update(session.scalars(select(models.InfrastructureColdStorageStatistic.facility_category)).all())
        values.update(session.scalars(select(models.InfrastructureProject.original_project_category)).all())
        return {"values": sorted(values)}

    @app.get("/api/v1/infrastructure/statistics", response_model=schemas.InfrastructureStatisticsOut)
    def statistics(session=Depends(session_dependency)):
        available(); warehouses_count = session.scalar(select(func.count()).select_from(models.InfrastructureWarehouse)) or 0
        cold_count = session.scalar(select(func.count()).select_from(models.InfrastructureColdStorageStatistic)) or 0
        project_count = session.scalar(select(func.count()).select_from(models.InfrastructureProject)) or 0
        status_counts = {status: session.scalar(select(func.count()).select_from(models.InfrastructureProject).where(models.InfrastructureProject.normalized_project_status == status)) or 0 for status in ("completed", "under_implementation", "unknown")}
        unresolved = session.scalar(select(func.count()).select_from(models.InfrastructureColdStorageStatistic).where(models.InfrastructureColdStorageStatistic.parsed_decimal_text.is_(None))) or 0
        return {"warehouse_directory_records": warehouses_count, "warehouse_directory_districts": len(set(session.scalars(select(models.InfrastructureWarehouse.normalized_district_label)).all())), "cold_storage_observations": cold_count, "project_records": project_count, "project_status_counts": status_counts, "unresolved_value_count": unresolved, "review_status_counts": {}, "limitations": ["Warehouse directory records are not verified operational facility counts", "Historical cold-storage statistics are not district facility inventories", "Projects are not operational facilities", "No cross-domain aggregation is performed"]}
