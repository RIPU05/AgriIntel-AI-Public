"""Local versioned FastAPI application."""

from contextlib import asynccontextmanager
from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import BadZipFile

from fastapi import Depends, FastAPI, File, Form, HTTPException, Query, Request, UploadFile
from fastapi.responses import JSONResponse, Response
from pydantic import ValidationError
from sqlalchemy import select

from . import imports as source_registry, models, reporting, repository, review, schemas
from . import document_preview
from .ai.evidence import EvidenceUnavailable
from .ai.provider import ProviderFailure
from .ai.research import ResearchQuery, ResearchQueryError, ResearchResponse, ResearchReadiness, answer as research_answer, readiness as research_readiness
from .ai.schemas import AnalysisRequest, AnalysisResponse, Readiness
from .ai.service import AIService
from .ai.validation import InvalidAnalysis
from .auth import COOKIE, LoginRequest, OperatorAuth, TTL_SECONDS
from .infrastructure_api import register_infrastructure_routes
from .database import (crop_schema_installed, initialize, make_engine, make_read_only_engine,
                       market_schema_installed, needs_review_upgrade, session_factory)

MAX_CSV_XLSX_BYTES = 10 * 1024 * 1024
MAX_PDF_BYTES = 20 * 1024 * 1024


def create_app(database_url: str | None = None, *, review_mode: str | None = None,
               ingestion_mode: str | None = None, export_mode: str | None = None,
               allow_test_client: bool = False, enforce_auth: bool = False,
               ai_provider=None, ai_enabled: bool | None = None) -> FastAPI:
    if allow_test_client and "PYTEST_CURRENT_TEST" not in os.environ:
        raise RuntimeError("Test-client bypass is available only during pytest execution")
    if ai_provider is not None and not allow_test_client:
        raise ValueError("AI provider injection is available only to isolated tests")
    read_only_setting = os.getenv("AGRIINTEL_DATABASE_READ_ONLY")
    database_read_only = (read_only_setting == "1") if read_only_setting is not None else database_url is None
    selected_url = database_url or os.getenv("AGRIINTEL_DATABASE_URL", "sqlite:///data/local/agriintel.sqlite3")
    read_only_path = Path(selected_url.removeprefix("sqlite:///" )).resolve() if database_read_only else None
    engine = make_read_only_engine(selected_url) if database_read_only else make_engine(database_url)
    sessions = session_factory(engine)
    mode = review_mode if review_mode is not None else os.getenv("AGRIINTEL_REVIEW_MODE", "read_only")
    import_mode = ingestion_mode if ingestion_mode is not None else os.getenv("AGRIINTEL_INGESTION_MODE", "read_only")
    report_mode = export_mode if export_mode is not None else os.getenv("AGRIINTEL_EXPORT_MODE", "read_only")
    test_copy = (os.getenv("AGRIINTEL_REVIEW_TEST_COPY") == "1" and
        Path(engine.url.database or "").name.startswith("agriintel-review-"))
    ingestion_copy = (os.getenv("AGRIINTEL_INGESTION_TEST_COPY") == "1" and
        Path(engine.url.database or "").name.startswith("agriintel-ingestion-"))
    report_copy = (os.getenv("AGRIINTEL_EXPORT_TEST_COPY") == "1" and
        Path(engine.url.database or "").name.startswith("agriintel-report-"))
    ai_service = AIService(engine.url.database, provider=ai_provider, enabled=ai_enabled)
    operator_auth = OperatorAuth()

    @asynccontextmanager
    async def lifespan(app):
        if database_read_only:
            if not read_only_path or not read_only_path.is_file():
                raise FileNotFoundError("Read-only database file is unavailable")
            with engine.connect() as connection:
                if connection.exec_driver_sql("PRAGMA query_only").scalar() != 1:
                    raise RuntimeError("Read-only database connection could not be verified")
        else:
            initialize(engine)
        yield
        engine.dispose()

    app = FastAPI(title="AgriIntel AI local research API", lifespan=lifespan,
                  docs_url=None, redoc_url=None, openapi_url=None)
    app.state.engine = engine
    app.state.ai_service = ai_service
    app.state.operator_auth = operator_auth
    register_infrastructure_routes(app, engine=engine, session_factory=sessions)

    @app.middleware("http")
    async def require_operator_for_research(request: Request, call_next):
        path = request.url.path
        test_bypass = allow_test_client and not enforce_auth and request.client and request.client.host == "testclient"
        if path.startswith("/api/v1/") and path != "/api/v1/auth/login" and not test_bypass:
            try:
                request.state.operator, _ = operator_auth.require(request,
                    csrf=request.method not in {"GET", "HEAD", "OPTIONS"})
            except HTTPException as exc:
                return JSONResponse({"detail": exc.detail}, status_code=exc.status_code,
                    headers={"Cache-Control": "no-store"})
        response = await call_next(request)
        if path.startswith("/api/v1/"):
            response.headers["Cache-Control"] = "no-store"
        return response

    @app.post("/api/v1/auth/login")
    async def operator_login(request: Request, response: Response):
        chunks = []
        size = 0
        async for chunk in request.stream():
            size += len(chunk)
            if size > 2048:
                raise HTTPException(413, "Authentication request too large")
            chunks.append(chunk)
        try:
            body = LoginRequest.model_validate_json(b"".join(chunks))
        except ValidationError as exc:
            raise HTTPException(400, "Invalid authentication request") from exc
        token, _ = operator_auth.login(body.username, body.password,
            request.client.host if request.client else "")
        response.set_cookie(COOKIE, token, max_age=TTL_SECONDS, httponly=True,
            secure=operator_auth.secure_cookie or request.url.scheme == "https", samesite="strict", path="/")
        response.headers["Cache-Control"] = "no-store"
        return {"operator": operator_auth.operator}

    @app.get("/api/v1/auth/session")
    def operator_session(request: Request, response: Response):
        operator, csrf = operator_auth.require(request)
        response.headers["Cache-Control"] = "no-store"
        return {"operator": operator, "csrf_token": csrf}

    @app.post("/api/v1/auth/logout")
    def operator_logout(request: Request, response: Response):
        operator_auth.require(request, csrf=True)
        operator_auth.logout(request)
        response.delete_cookie(COOKIE, path="/", samesite="strict",
            secure=operator_auth.secure_cookie or request.url.scheme == "https", httponly=True)
        response.headers["Cache-Control"] = "no-store"
        return {"logged_out": True}

    @app.middleware("http")
    async def reject_unready_import_before_body(request: Request, call_next):
        if request.method == "POST" and request.url.path == "/api/v1/imports":
            test_bypass = allow_test_client and not enforce_auth and request.client and request.client.host == "testclient"
            if not test_bypass:
                try:
                    operator_auth.require(request, csrf=True)
                except HTTPException as exc:
                    return JSONResponse({"detail": exc.detail}, status_code=exc.status_code,
                        headers={"Cache-Control": "no-store"})
            client_host = request.client.host if request.client else ""
            local_client = client_host in {"127.0.0.1", "::1"} or (allow_test_client and client_host == "testclient")
            if import_mode != "local" or (not ingestion_copy and not allow_test_client) or not local_client or needs_review_upgrade(engine):
                return JSONResponse({"detail": "Ingestion unavailable; inspect ingestion readiness"}, status_code=503,
                    headers={"Cache-Control": "no-store"})
        return await call_next(request)

    def get_session():
        with sessions() as session:
            yield session

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.get("/api/v1/ai/readiness", response_model=Readiness)
    def ai_readiness(request: Request):
        return ai_service.readiness(request.client.host if request.client else "",
            allow_test_client=allow_test_client)

    @app.post("/api/v1/ai/evidence-analysis", response_model=AnalysisResponse)
    def ai_evidence_analysis(body: AnalysisRequest, request: Request, session=Depends(get_session)):
        readiness = ai_service.readiness(request.client.host if request.client else "",
            allow_test_client=allow_test_client)
        if not readiness["enabled"]:
            raise HTTPException(503, "AI analysis unavailable; inspect AI readiness")
        try:
            return ai_service.analyze(session, body)
        except EvidenceUnavailable as exc:
            raise HTTPException(422, str(exc)) from exc
        except InvalidAnalysis as exc:
            raise HTTPException(502, str(exc)) from exc
        except ProviderFailure as exc:
            raise HTTPException(429 if "Wait before" in str(exc) else 503, str(exc)) from exc
        except Exception as exc:
            raise HTTPException(502, "AI analysis failed without changing research data") from exc

    @app.get("/api/v1/ai/research/readiness", response_model=ResearchReadiness)
    def ai_research_readiness(session=Depends(get_session)):
        return research_readiness(session)

    @app.post("/api/v1/ai/research/query", response_model=ResearchResponse)
    def ai_research_query(body: ResearchQuery, session=Depends(get_session)):
        try:
            return research_answer(session, body)
        except ResearchQueryError as exc:
            raise HTTPException(422, str(exc)) from exc
        except Exception as exc:
            raise HTTPException(502, "Research query failed without changing research data") from exc

    @app.get("/api/v1/extraction/readiness", response_model=document_preview.ExtractionReadiness)
    def extraction_readiness(request: Request):
        client_host = request.client.host if request.client else ""
        loopback = client_host in {"127.0.0.1", "::1"} or (allow_test_client and client_host == "testclient")
        return document_preview.readiness(loopback=loopback)

    @app.post("/api/v1/extraction/preview", response_model=document_preview.ExtractionPreview)
    async def extraction_preview(request: Request, source_id: str = Form(...), document: UploadFile = File(...), session=Depends(get_session)):
        client_host = request.client.host if request.client else ""
        loopback = client_host in {"127.0.0.1", "::1"} or (allow_test_client and client_host == "testclient")
        if not loopback:
            raise HTTPException(403, "Document preview is available only from the local loopback client")
        if source_id not in source_registry.SOURCES:
            raise HTTPException(422, "Registered source context is required")
        filename = Path(document.filename or "document").name
        suffix = Path(filename).suffix.lower()
        maximum = document_preview.MAX_BYTES.get(suffix)
        if maximum is None:
            raise HTTPException(422, "Unsupported document type; use PDF, CSV or XLSX")
        with TemporaryDirectory(prefix="agriintel-preview-") as directory:
            path = Path(directory) / ("document" + suffix)
            try:
                await _save_limited(document, path, maximum)
                return document_preview.preview(path, filename=filename, source_id=source_id, session=session)
            except document_preview.PreviewError as exc:
                session.rollback()
                raise HTTPException(422, str(exc)) from exc
            except (BadZipFile, UnicodeError, StopIteration, ValueError) as exc:
                session.rollback()
                raise HTTPException(422, "Document could not be safely processed") from exc

    @app.get("/api/v1/sources", response_model=list[schemas.SourceOut])
    def sources(session=Depends(get_session)):
        return session.scalars(select(models.Source).order_by(models.Source.id)).all()

    def catalogue_entry(source):
        return {"id": source.id, "title": source.title, "publisher": source.publisher,
            "original_url": source.url, "expected_pdf_sha256": source.source_sha256,
            "publication_date": source.publication_date, "access_method": source.access_method,
            "reference_period_notes": source.reference_period_note, "original_format": "PDF",
            "domain": "Historical FPO records",
            "extraction_support": "reviewed_csv_xlsx_with_matched_pdf",
            "input_formats": ["CSV", "XLSX"], "district_parameter_supported": False,
            "limitations": ["Selected historical rows only; not a current directory",
                "PDF reference/list-as-of date is not established",
                "Import requires a matching PDF and a separately reviewed row file; no automatic web retrieval"]}

    @app.get("/api/v1/source-catalogue", response_model=list[schemas.CatalogSource])
    def source_catalogue():
        return [catalogue_entry(source) for source in source_registry.SOURCES.values()]

    @app.get("/api/v1/source-catalogue/{source_id}", response_model=schemas.CatalogSource)
    def catalogue_source(source_id: str):
        source = source_registry.SOURCES.get(source_id)
        if source is None:
            raise HTTPException(404, "Registered source not found")
        return catalogue_entry(source)

    def ingestion_readiness_state(request: Request, source_id: str | None):
        schema_compatible = not needs_review_upgrade(engine)
        client_host = request.client.host if request.client else ""
        local_client = client_host in {"127.0.0.1", "::1"} or (allow_test_client and client_host == "testclient")
        source_supported = source_id in source_registry.SOURCES
        prerequisites = []
        if not schema_compatible:
            prerequisites.append("Database schema upgrade required")
        if import_mode != "local":
            prerequisites.append("Local ingestion mode not enabled")
        if not ingestion_copy and not allow_test_client:
            prerequisites.append("Isolated ingestion test copy required")
        if not local_client:
            prerequisites.append("Loopback client required")
        if not source_supported:
            prerequisites.append("Registered supported source required")
        writes_enabled = not prerequisites
        state = "migration_required" if not schema_compatible else "local_ingestion_available" if writes_enabled else "read_only"
        return {"state": state, "schema_compatible": schema_compatible,
            "writes_enabled": writes_enabled, "prerequisites": prerequisites,
            "data_context": "isolated_test_copy" if ingestion_copy else "local_research",
            "source_supported": source_supported}

    @app.get("/api/v1/ingestion/readiness", response_model=schemas.IngestionReadiness)
    def ingestion_readiness(request: Request, source_id: str | None = None):
        return ingestion_readiness_state(request, source_id)

    @app.get("/api/v1/sources/{source_id}", response_model=schemas.SourceOut)
    def source(source_id: str, session=Depends(get_session)):
        result = session.get(models.Source, source_id)
        if result is None:
            raise HTTPException(404, "Source not found")
        return result

    def crop_readiness_state():
        try:
            installed = crop_schema_installed(engine)
            if not installed:
                return {"state": "crop_schema_not_installed", "schema_installed": False,
                    "observation_count": 0, "data_context": "none", "writes_enabled": False,
                    "prerequisites": ["Run the explicit crop migration against an approved database target"]}
            required = {"id", "source_id", "original_district_name", "normalized_crop_name", "parsed_numeric_value", "row_type"}
            with engine.connect() as connection:
                columns = {row[1] for row in connection.exec_driver_sql("PRAGMA table_info(crop_statistics)")}
            if not required <= columns:
                return {"state": "incompatible_schema", "schema_installed": True, "observation_count": 0,
                    "data_context": "none", "writes_enabled": False, "prerequisites": ["Crop schema is incompatible"]}
            count = session_factory(engine)()
            try:
                total = count.query(models.CropStatistic).count()
            finally:
                count.close()
            if total == 0:
                return {"state": "empty", "schema_installed": True, "observation_count": 0,
                    "data_context": "none", "writes_enabled": False, "prerequisites": ["Approved crop dataset is required"]}
            with engine.connect() as connection:
                restricted = bool(connection.exec_driver_sql("SELECT 1 FROM crop_statistics WHERE source_id LIKE 'rajasthan_%' LIMIT 1").scalar())
            return {"state": "restricted_dataset_access" if restricted else "synthetic_test_dataset",
                "schema_installed": True, "observation_count": total,
                "data_context": "genuine_restricted" if restricted else "synthetic",
                "writes_enabled": False,
                "prerequisites": ["Source redistribution rights remain unresolved"] if restricted else []}
        except Exception:
            return {"state": "database_unavailable", "schema_installed": False, "observation_count": 0,
                "data_context": "none", "writes_enabled": False, "prerequisites": ["Database unavailable"]}

    def crop_exact_value(observation):
        if observation.parsed_numeric_value is None or observation.original_numeric_value is None:
            return None
        try:
            return Decimal(observation.original_numeric_value.replace(",", "")).quantize(Decimal("0.0001"))
        except (InvalidOperation, ValueError):
            return None

    def crop_observation_view(observation):
        source = observation.source
        return {"id": observation.id, "source_id": observation.source_id, "source_title": source.title,
            "publisher": source.publisher, "original_url": source.original_url,
            "source_sha256": source.source_sha256, "state": observation.state,
            "original_district_name": observation.original_district_name,
            "normalized_district_name": observation.normalized_district_name,
            "original_crop_name": observation.original_crop_name,
            "normalized_crop_name": observation.normalized_crop_name,
            "season": observation.season, "statistical_measure": observation.statistical_measure,
            "reference_period": observation.reference_period,
            "original_numeric_value": observation.original_numeric_value,
            "parsed_numeric_value": crop_exact_value(observation),
            "original_unit": observation.original_unit, "normalized_unit": observation.normalized_unit,
            "physical_pdf_page": observation.physical_pdf_page, "printed_page": observation.printed_page,
            "table_identifier": observation.table_identifier, "table_title": observation.table_title,
            "row_locator": observation.row_locator, "column_locator": observation.column_locator,
            "extraction_warnings": [*observation.quality_issues], "quality_issues": observation.quality_issues,
            "row_type": observation.row_type, "review_status": observation.review_status}

    @app.get("/api/v1/crops/readiness", response_model=schemas.CropReadiness)
    def crop_readiness():
        return crop_readiness_state()

    def crop_filters(district, crop, category, reference_period, season, statistical_measure, unit, source_id, geography, review_status, category_level):
        if category_level == "individual" and category == "total":
            raise HTTPException(422, "Combined TOTAL is not an individual crop")
        if category_level == "combined" and category not in (None, "total"):
            raise HTTPException(422, "Only TOTAL is a supported combined category")
        if geography not in {"district", "state_total", "all"}:
            raise HTTPException(422, "Unsupported geographic aggregation level")
        if category_level == "individual":
            return district, crop or category, reference_period, season, statistical_measure, unit, source_id, geography, review_status
        if category_level == "combined":
            return district, "total", reference_period, season, statistical_measure, unit, source_id, geography, review_status
        return district, crop or category, reference_period, season, statistical_measure, unit, source_id, geography, review_status

    @app.get("/api/v1/crops/observations", response_model=list[schemas.CropObservationOut])
    def crop_observations(district: str | None = Query(None, max_length=200), crop: str | None = Query(None, max_length=100),
                          category: str | None = Query(None, max_length=100), reference_period: str | None = Query(None, max_length=50),
                          season: str | None = Query(None, max_length=30), statistical_measure: str | None = Query(None, max_length=30),
                          unit: str | None = Query(None, max_length=30), source_id: str | None = Query(None, max_length=100),
                          geography: str = Query("district"), category_level: schemas.CropCategoryLevel = "all",
                          review_status: schemas.CropReviewStatus | None = None,
                          limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0), session=Depends(get_session)):
        if crop and category and crop != category:
            raise HTTPException(422, "crop and category filters must agree")
        if not crop_schema_installed(engine):
            raise HTTPException(503, "Crop schema unavailable; inspect crop readiness")
        district, crop, reference_period, season, statistical_measure, unit, source_id, geography, review_status = crop_filters(
            district, crop, category, reference_period, season, statistical_measure, unit, source_id, geography, review_status, category_level)
        rows = session.scalars(repository.crop_query(district=district, crop=crop, reference_period=reference_period,
            season=season, statistical_measure=statistical_measure, unit=unit, source_id=source_id,
            geography=geography, review_status=review_status, category_level=category_level).limit(limit).offset(offset)).all()
        return [crop_observation_view(row) for row in rows]

    @app.get("/api/v1/crops/observations/{observation_id}", response_model=schemas.CropObservationOut)
    def crop_observation(observation_id: int, session=Depends(get_session)):
        if not crop_schema_installed(engine):
            raise HTTPException(503, "Crop schema unavailable; inspect crop readiness")
        result = session.get(models.CropStatistic, observation_id)
        if result is None:
            raise HTTPException(404, "Crop observation not found")
        return crop_observation_view(result)

    @app.get("/api/v1/crops/observations/{observation_id}/evidence", response_model=schemas.CropObservationOut)
    def crop_observation_evidence(observation_id: int, session=Depends(get_session)):
        return crop_observation(observation_id, session)

    @app.get("/api/v1/crops/districts", response_model=schemas.CropCoverageOut)
    def crop_districts(session=Depends(get_session)):
        if not crop_schema_installed(engine):
            raise HTTPException(503, "Crop schema unavailable; inspect crop readiness")
        return {"values": session.scalars(select(models.CropStatistic.normalized_district_name).where(models.CropStatistic.row_type == "district").distinct().order_by(models.CropStatistic.normalized_district_name)).all()}

    @app.get("/api/v1/crops/categories", response_model=schemas.CropCoverageOut)
    def crop_categories(session=Depends(get_session)):
        if not crop_schema_installed(engine):
            raise HTTPException(503, "Crop schema unavailable; inspect crop readiness")
        return {"values": session.scalars(select(models.CropStatistic.normalized_crop_name).where(models.CropStatistic.row_type == "district").distinct().order_by(models.CropStatistic.normalized_crop_name)).all()}

    @app.get("/api/v1/crops/statistics", response_model=schemas.CropStatisticsOut)
    def crop_statistics(crop: str | None = Query(None, max_length=100), district: str | None = Query(None, max_length=200),
                        reference_period: str | None = Query(None, max_length=50), season: str | None = Query(None, max_length=30),
                        statistical_measure: str | None = Query(None, max_length=30), unit: str | None = Query(None, max_length=30),
                        session=Depends(get_session)):
        if not crop_schema_installed(engine):
            raise HTTPException(503, "Crop schema unavailable; inspect crop readiness")
        if not crop:
            raise HTTPException(422, "A single crop/category is required for deterministic totals")
        rows = session.scalars(repository.crop_query(crop=crop, district=district, reference_period=reference_period,
            season=season, statistical_measure=statistical_measure, unit=unit, geography="district")).all()
        scopes = {(row.source_id, row.reference_period, row.season, row.statistical_measure, row.normalized_unit)
                  for row in rows}
        cells = [(row.source_id, row.table_identifier, row.physical_pdf_page, row.row_locator,
                  row.column_locator, row.statistical_measure) for row in rows]
        values = [crop_exact_value(row) for row in rows]
        limitations = ["Deterministic district-row sum; state totals and combined categories are not mixed"]
        if len(scopes) > 1:
            limitations.append("Comparison omitted: source, period, season, measure or unit differs across claims")
        if len(cells) != len(set(cells)) or any("conflict" in str(issue).lower() for row in rows for issue in row.quality_issues):
            limitations.append("Comparison omitted: conflicting claims share an evidence cell or require review")
        if rows and any(value is None for value in values):
            limitations.append("Comparison omitted: missing or unresolved exact numeric value")
        compatible = bool(rows) and len(scopes) == 1 and len(cells) == len(set(cells)) and len(limitations) == 1 and all(value is not None for value in values)
        selected_unit = next((row.normalized_unit for row in rows if row.normalized_unit), None)
        return {"count": len(rows), "total": sum(values, Decimal(0)) if compatible else None, "unit": selected_unit,
            "filters": {"crop": crop, "district": district, "reference_period": reference_period, "season": season, "statistical_measure": statistical_measure, "unit": unit},
            "limitations": limitations}

    @app.get("/api/v1/crops/published-totals", response_model=list[schemas.CropPublishedTotalOut])
    def crop_published_totals(crop: str | None = Query(None, max_length=100), reference_period: str | None = Query(None, max_length=50), session=Depends(get_session)):
        if not crop_schema_installed(engine):
            raise HTTPException(503, "Crop schema unavailable; inspect crop readiness")
        query = repository.crop_query(crop=crop, reference_period=reference_period, geography="state_total")
        rows = session.scalars(query).all()
        return [{"crop_name": row.normalized_crop_name, "value": crop_exact_value(row),
            "original_numeric_value": row.original_numeric_value, "unit": row.normalized_unit,
            "reference_period": row.reference_period, "source_id": row.source_id,
            "evidence_page": row.physical_pdf_page, "row_locator": row.row_locator,
            "column_locator": row.column_locator} for row in rows]

    def market_schema_compatible():
        if not market_schema_installed(engine):
            return False
        required = {"id", "source_id", "import_run_id", "original_district_label", "normalized_commodity_label",
                    "parsed_decimal_value", "parsed_decimal_text", "geographic_aggregation_level", "commodity_aggregation_level"}
        with engine.connect() as connection:
            columns = {row[1] for row in connection.exec_driver_sql("PRAGMA table_info(market_arrivals)")}
        return required <= columns

    def market_readiness_state():
        try:
            installed = market_schema_installed(engine)
            if not installed:
                return {"state": "market_schema_not_installed", "schema_installed": False,
                    "observation_count": 0, "data_context": "none", "writes_enabled": False,
                    "prerequisites": ["Run the explicit market migration against an approved database target"]}
            if not market_schema_compatible():
                return {"state": "incompatible_schema", "schema_installed": True, "observation_count": 0,
                    "data_context": "none", "writes_enabled": False, "prerequisites": ["Market schema is incompatible"]}
            with session_factory(engine)() as count_session:
                total = count_session.query(models.MarketArrival).count()
            if total == 0:
                return {"state": "empty", "schema_installed": True, "observation_count": 0,
                    "data_context": "none", "writes_enabled": False, "prerequisites": ["An authorized market dataset is required"]}
            with engine.connect() as connection:
                restricted = bool(connection.exec_driver_sql("SELECT 1 FROM market_arrivals WHERE source_id LIKE 'rajasthan_%' LIMIT 1").scalar())
            return {"state": "restricted_dataset_access" if restricted else "synthetic_test_dataset",
                "schema_installed": True, "observation_count": total,
                "data_context": "genuine_restricted" if restricted else "synthetic",
                "writes_enabled": False,
                "prerequisites": ["Source redistribution rights remain unresolved"] if restricted else []}
        except Exception:
            return {"state": "database_unavailable", "schema_installed": False, "observation_count": 0,
                "data_context": "none", "writes_enabled": False, "prerequisites": ["Database unavailable"]}

    def market_exact_value(observation):
        if observation.parsed_decimal_text is not None:
            try:
                return Decimal(observation.parsed_decimal_text)
            except InvalidOperation:
                return None
        if observation.parsed_decimal_value is None or observation.original_numeric_value is None:
            return None
        try:
            return Decimal(observation.original_numeric_value.replace(",", "")).quantize(Decimal("0.0001"))
        except (InvalidOperation, ValueError):
            return None

    def market_arrival_view(observation):
        source = observation.source
        return {"id": observation.id, "source_id": observation.source_id, "source_title": source.title,
            "publisher": source.publisher, "original_url": source.original_url,
            "source_sha256": observation.source_sha256, "reference_period": observation.reference_period,
            "state": observation.state, "original_district_label": observation.original_district_label,
            "normalized_district_label": observation.normalized_district_label,
            "historical_geographic_scope": observation.historical_geographic_scope,
            "original_commodity_label": observation.original_commodity_label,
            "normalized_commodity_label": observation.normalized_commodity_label,
            "commodity_aggregation_level": observation.commodity_aggregation_level,
            "statistical_measure": observation.statistical_measure,
            "original_numeric_value": observation.original_numeric_value,
            "parsed_decimal_value": market_exact_value(observation),
            "original_measurement_unit": observation.original_measurement_unit,
            "normalized_unit": observation.normalized_unit,
            "geographic_aggregation_level": observation.geographic_aggregation_level,
            "physical_pdf_page": observation.physical_pdf_page, "printed_page": observation.printed_page,
            "table_identifier": observation.table_identifier, "table_title": observation.table_title,
            "section_title": observation.section_title, "row_locator": observation.row_locator,
            "column_locator": observation.column_locator,
            "extraction_warnings": observation.extraction_warnings,
            "quality_issues": observation.quality_issues, "review_status": observation.review_status}

    def market_filters(district, commodity, category, geography, category_level):
        if commodity and category and commodity != category:
            raise HTTPException(422, "commodity and category filters must agree")
        if category_level == "combined" and geography == "district" and category not in (None, "total") and commodity not in (None, "total"):
            raise HTTPException(422, "Only TOTAL is a supported combined category")
        return district, commodity or category, geography, category_level

    @app.get("/api/v1/markets/readiness", response_model=schemas.MarketReadiness)
    def market_readiness():
        return market_readiness_state()

    @app.get("/api/v1/markets/arrivals", response_model=list[schemas.MarketArrivalOut])
    def market_arrivals(district: str | None = Query(None, max_length=200),
                        commodity: str | None = Query(None, max_length=100),
                        category: str | None = Query(None, max_length=100),
                        reference_period: str | None = Query(None, max_length=50),
                        unit: str | None = Query(None, max_length=50),
                        statistical_measure: str | None = Query(None, max_length=50),
                        source_id: str | None = Query(None, max_length=100),
                        geography: schemas.MarketGeography = "district",
                        category_level: schemas.MarketCategoryLevel = "all",
                        review_status: schemas.ReviewStatusFilter | None = None,
                        limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0),
                        session=Depends(get_session)):
        if not market_schema_compatible():
            raise HTTPException(503, "Market schema unavailable; inspect market readiness")
        district, commodity, geography, category_level = market_filters(district, commodity, category, geography, category_level)
        rows = session.scalars(repository.market_arrival_query(
            district=district, commodity=commodity, reference_period=reference_period, unit=unit,
            statistical_measure=statistical_measure, source_id=source_id, geography=geography,
            review_status=review_status, category_level=category_level).limit(limit).offset(offset)).all()
        return [market_arrival_view(row) for row in rows]

    @app.get("/api/v1/markets/arrivals/{observation_id}", response_model=schemas.MarketArrivalOut)
    def market_arrival(observation_id: int, session=Depends(get_session)):
        if not market_schema_compatible():
            raise HTTPException(503, "Market schema unavailable; inspect market readiness")
        result = session.get(models.MarketArrival, observation_id)
        if result is None:
            raise HTTPException(404, "Market arrival observation not found")
        return market_arrival_view(result)

    @app.get("/api/v1/markets/arrivals/{observation_id}/evidence", response_model=schemas.MarketArrivalOut)
    def market_arrival_evidence(observation_id: int, session=Depends(get_session)):
        return market_arrival(observation_id, session)

    @app.get("/api/v1/markets/districts", response_model=schemas.MarketCoverageOut)
    def market_districts(session=Depends(get_session)):
        if not market_schema_compatible():
            raise HTTPException(503, "Market schema unavailable; inspect market readiness")
        return {"values": session.scalars(select(models.MarketArrival.normalized_district_label).where(
            models.MarketArrival.geographic_aggregation_level == "district").distinct().order_by(models.MarketArrival.normalized_district_label)).all()}

    @app.get("/api/v1/markets/commodities", response_model=schemas.MarketCoverageOut)
    def market_commodities(session=Depends(get_session)):
        if not market_schema_compatible():
            raise HTTPException(503, "Market schema unavailable; inspect market readiness")
        return {"values": session.scalars(select(models.MarketArrival.normalized_commodity_label).where(
            models.MarketArrival.geographic_aggregation_level == "district").distinct().order_by(models.MarketArrival.normalized_commodity_label)).all()}

    @app.get("/api/v1/markets/statistics", response_model=schemas.MarketStatisticsOut)
    def market_statistics(district: str | None = Query(None, max_length=200), commodity: str | None = Query(None, max_length=100),
                          category: str | None = Query(None, max_length=100), reference_period: str | None = Query(None, max_length=50),
                          unit: str | None = Query(None, max_length=50), statistical_measure: str | None = Query(None, max_length=50),
                          source_id: str | None = Query(None, max_length=100), geography: schemas.MarketGeography = "district",
                          category_level: schemas.MarketCategoryLevel = "all", review_status: schemas.ReviewStatusFilter | None = None,
                          session=Depends(get_session)):
        if not market_schema_compatible():
            raise HTTPException(503, "Market schema unavailable; inspect market readiness")
        district, commodity, geography, category_level = market_filters(district, commodity, category, geography, category_level)
        rows = session.scalars(repository.market_arrival_query(district=district, commodity=commodity,
            reference_period=reference_period, unit=unit, statistical_measure=statistical_measure,
            source_id=source_id, geography=geography, review_status=review_status,
            category_level=category_level)).all()
        comparisons_rows = session.scalars(repository.market_arrival_query(district=None, commodity=commodity,
            reference_period=reference_period, unit=unit, statistical_measure=statistical_measure,
            source_id=source_id, geography="all", review_status=review_status,
            category_level=category_level)).all()
        districts = [row for row in comparisons_rows if row.geographic_aggregation_level == "district"]
        totals = [row for row in comparisons_rows if row.geographic_aggregation_level == "state"]
        comparisons = []
        comparison_limitations: list[str] = []
        for total in totals:
            compatible = [row for row in districts if row.source_id == total.source_id
                          and row.normalized_commodity_label == total.normalized_commodity_label
                          and row.reference_period == total.reference_period and row.normalized_unit == total.normalized_unit
                          and row.statistical_measure == total.statistical_measure]
            keys = [row.logical_cell_key for row in compatible]
            if len(keys) != len(set(keys)):
                comparison_limitations.append(
                    f"Comparison omitted for {total.normalized_commodity_label} {total.reference_period}: conflicting claims share a source cell"
                )
                continue
            if any("conflicting_claim_at_same_logical_source_location" in row.quality_issues for row in compatible + [total]):
                comparison_limitations.append(
                    f"Comparison omitted for {total.normalized_commodity_label} {total.reference_period}: a conflicting claim requires human review"
                )
                continue
            values = [market_exact_value(row) for row in compatible]
            total_value = market_exact_value(total)
            if compatible and all(value is not None for value in values) and total_value is not None:
                district_sum = sum(values, 0)
                comparisons.append({"commodity": total.normalized_commodity_label, "reference_period": total.reference_period,
                    "district_count": len(compatible), "district_sum": district_sum,
                    "published_total": total_value, "difference": total_value - district_sum,
                    "status": "match" if total_value == district_sum else "discrepancy"})
        status_counts = {}
        for row in rows:
            status_counts[row.review_status] = status_counts.get(row.review_status, 0) + 1
        return {"observation_count": len(rows),
            "district_coverage": len({row.normalized_district_label for row in rows if row.geographic_aggregation_level == "district"}),
            "commodity_coverage": len({row.normalized_commodity_label for row in rows}),
            "reference_period_coverage": len({row.reference_period for row in rows}),
            "unresolved_value_count": sum(market_exact_value(row) is None for row in rows),
            "review_status_counts": status_counts,
            "compatible_district_comparisons": comparisons,
            "published_total_comparisons": comparisons,
            "filters": {"district": district, "commodity": commodity, "reference_period": reference_period,
                "unit": unit, "statistical_measure": statistical_measure, "source_id": source_id,
                "geography": geography, "category_level": category_level, "review_status": review_status},
            "limitations": ["Historical annual district arrivals; not current trading activity", "No price analytics are available", *comparison_limitations]}

    @app.get("/api/v1/markets/published-totals", response_model=list[schemas.MarketPublishedTotalOut])
    def market_published_totals(commodity: str | None = Query(None, max_length=100),
                                reference_period: str | None = Query(None, max_length=50), session=Depends(get_session)):
        if not market_schema_compatible():
            raise HTTPException(503, "Market schema unavailable; inspect market readiness")
        rows = session.scalars(repository.market_arrival_query(commodity=commodity, reference_period=reference_period, geography="state")).all()
        return [{"commodity_label": row.original_commodity_label, "value": market_exact_value(row),
            "original_numeric_value": row.original_numeric_value, "unit": row.normalized_unit,
            "reference_period": row.reference_period, "source_id": row.source_id,
            "evidence_page": row.physical_pdf_page, "row_locator": row.row_locator,
            "column_locator": row.column_locator} for row in rows]

    @app.get("/api/v1/records", response_model=list[schemas.RecordOut])
    def records(district: str | None = None, review_status: str | None = None,
                search: str | None = None, limit: int = Query(50, ge=1, le=200),
                offset: int = Query(0, ge=0), session=Depends(get_session)):
        return session.scalars(repository.record_query(district=district, review_status=review_status,
            search=search).limit(limit).offset(offset)).all()

    @app.get("/api/v1/records/{record_id}", response_model=schemas.RecordOut)
    def record(record_id: int, session=Depends(get_session)):
        result = session.get(models.FpoRecord, record_id)
        if result is None:
            raise HTTPException(404, "Record not found")
        return result

    @app.get("/api/v1/districts")
    def districts(session=Depends(get_session)):
        return session.scalars(select(models.FpoRecord.district).where(models.FpoRecord.district.is_not(None))
            .distinct().order_by(models.FpoRecord.district)).all()

    @app.get("/api/v1/statistics")
    def statistics(session=Depends(get_session)):
        return repository.statistics(session)

    def export_readiness_state(request: Request):
        client_host = request.client.host if request.client else ""
        local_client = client_host in {"127.0.0.1", "::1"} or (allow_test_client and client_host == "testclient")
        prerequisites = []
        if report_mode != "local":
            prerequisites.append("Local export mode not enabled")
        if not report_copy and not allow_test_client:
            prerequisites.append("Isolated report test copy required")
        if not local_client:
            prerequisites.append("Loopback client required")
        return {"enabled": not prerequisites,
            "state": "local_export_available" if not prerequisites else "read_only",
            "data_context": "isolated_test_copy" if report_copy else "local_research",
            "prerequisites": prerequisites, "max_rows": reporting.MAX_EXPORT_ROWS,
            "formats": ["csv", "xlsx"]}

    @app.get("/api/v1/reports/readiness", response_model=schemas.ExportReadiness)
    def report_readiness(request: Request):
        return export_readiness_state(request)

    @app.get("/api/v1/reports/summary", response_model=schemas.ReportSummary)
    def report_summary(district: str | None = Query(None, max_length=200),
                       review_status: schemas.ReviewStatusFilter | None = None,
                       search: str | None = Query(None, max_length=200),
                       session=Depends(get_session)):
        try:
            with session.begin():
                if session.bind.dialect.name == "sqlite":
                    session.connection().exec_driver_sql("BEGIN")
                records, sources, runs, _ = reporting.snapshot(session, district=district,
                    review_status=review_status, search=search)
                return reporting.summary(records, sources, runs)
        except OverflowError as exc:
            raise HTTPException(413, str(exc)) from exc

    @app.post("/api/v1/reports/export")
    def report_export(body: schemas.ExportRequest, http_request: Request, session=Depends(get_session)):
        if not export_readiness_state(http_request)["enabled"]:
            raise HTTPException(503, "Local export unavailable; inspect export readiness")
        try:
            with session.begin():
                if session.bind.dialect.name == "sqlite":
                    session.connection().exec_driver_sql("BEGIN")
                records, sources, runs, events = reporting.snapshot(session, district=body.district,
                    review_status=body.review_status, search=body.search)
                if not records:
                    raise HTTPException(404, "No records match the export filters")
                content = reporting.render_csv(records, sources) if body.format == "csv" else reporting.render_xlsx(
                    records, sources, runs, events, filters=body.model_dump())
        except OverflowError as exc:
            raise HTTPException(413, str(exc)) from exc
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d")
        media = "text/csv; charset=utf-8" if body.format == "csv" else "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        return Response(content, media_type=media, headers={"Content-Disposition":
            f'attachment; filename="agriintel-historical-fpo-{stamp}.{body.format}"',
            "Cache-Control": "no-store"})

    def review_readiness_state(request: Request):
        schema_compatible = not needs_review_upgrade(engine)
        client_host = request.client.host if request.client else ""
        local_client = client_host in {"127.0.0.1", "::1"} or (allow_test_client and client_host == "testclient")
        prerequisites = []
        if not schema_compatible:
            prerequisites.append("Review schema upgrade required")
        if mode != "local":
            prerequisites.append("Local review mode not enabled")
        if not test_copy and not allow_test_client:
            prerequisites.append("Isolated test copy required")
        if not local_client:
            prerequisites.append("Loopback client required")
        writes_enabled = not prerequisites
        state = "migration_required" if not schema_compatible else "local_review_available" if writes_enabled else "read_only"
        actions_by_status = {status: [action for action, transitions in review.TRANSITIONS.items()
            if status in transitions] for status in ("extracted", "needs_review", "human_verified", "rejected")}
        return {"state": state, "schema_compatible": schema_compatible,
            "writes_enabled": writes_enabled, "prerequisites": prerequisites,
            "reviewer_identity": "authenticated_operator" if getattr(request.state, "operator", None) else "self_reported",
            "data_context": "isolated_test_copy" if test_copy else "local_research",
            "actions_by_status": actions_by_status, "transitions": review.TRANSITIONS}

    @app.get("/api/v1/review/readiness", response_model=schemas.ReviewReadiness)
    def review_readiness(request: Request):
        return review_readiness_state(request)

    @app.get("/api/v1/review/queue", response_model=list[schemas.QueueItem])
    def review_queue(district: str | None = None, review_status: str | None = None,
                     limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0),
                     session=Depends(get_session)):
        legacy = needs_review_upgrade(engine)
        records = session.scalars(review.queue_query(district=district,
            review_status=review_status).limit(limit).offset(offset)).all()
        result = []
        for record in records:
            events = review.history(session, record.id, legacy=legacy)
            reason = (events[-1]["reason"] if legacy else events[-1].reason) if events else "; ".join(record.review_notes) or None
            result.append({**schemas.RecordOut.model_validate(record).model_dump(), "review_reason": reason})
        return result

    @app.get("/api/v1/records/{record_id}/evidence", response_model=schemas.EvidenceOut)
    def record_evidence(record_id: int, session=Depends(get_session)):
        try:
            record, source = review.evidence(session, record_id)
        except review.ReviewError as exc:
            raise HTTPException(exc.status_code, str(exc)) from exc
        return {"record": record, "source": source}

    @app.get("/api/v1/records/{record_id}/history", response_model=list[schemas.VerificationEventOut])
    def record_history(record_id: int, session=Depends(get_session)):
        try:
            return review.history(session, record_id, legacy=needs_review_upgrade(engine))
        except review.ReviewError as exc:
            raise HTTPException(exc.status_code, str(exc)) from exc

    @app.post("/api/v1/records/{record_id}/review", response_model=schemas.ReviewResult)
    def record_review(record_id: int, request: schemas.ReviewRequest, http_request: Request,
                      session=Depends(get_session)):
        readiness = review_readiness_state(http_request)
        if not readiness["writes_enabled"]:
            raise HTTPException(503, "Review writes unavailable; inspect review readiness")
        corrections = (request.corrections.model_dump(exclude_unset=True) if request.corrections else None)
        try:
            record, event = review.perform_review(session, record_id=record_id,
                action=request.action, reviewer=getattr(http_request.state, "operator", None) or request.reviewer,
                reason=request.reason,
                evidence_checked=request.evidence_checked, corrections=corrections,
                expected_status=request.expected_status,
                expected_updated_at=request.expected_updated_at)
        except review.ReviewError as exc:
            session.rollback()
            raise HTTPException(exc.status_code, str(exc)) from exc
        return {"record": record, "event": event}

    @app.get("/api/v1/imports", response_model=list[schemas.ImportOut])
    def imports(session=Depends(get_session)):
        return session.scalars(select(models.ImportRun).order_by(models.ImportRun.id)).all()

    @app.get("/api/v1/imports/{import_id}", response_model=schemas.ImportOut)
    def import_run(import_id: int, session=Depends(get_session)):
        result = session.get(models.ImportRun, import_id)
        if result is None:
            raise HTTPException(404, "Import not found")
        return result

    @app.post("/api/v1/imports", response_model=schemas.ImportSubmissionResult, status_code=201)
    async def upload_import(http_request: Request, source_id: str = Form(...), retrieved_on: date = Form(...),
                            review_file: UploadFile = File(...), source_pdf: UploadFile = File(...),
                            session=Depends(get_session)):
        supplied = await http_request.form()
        if set(supplied) - {"source_id", "retrieved_on", "review_file", "source_pdf"}:
            raise HTTPException(400, "Unsupported import parameter")
        readiness = ingestion_readiness_state(http_request, source_id)
        if not readiness["writes_enabled"]:
            raise HTTPException(400 if not readiness["source_supported"] else 503,
                "Unsupported source" if not readiness["source_supported"] else "Ingestion unavailable; inspect ingestion readiness")
        suffix = Path(review_file.filename or "").suffix.lower()
        if suffix not in {".csv", ".xlsx"} or Path(source_pdf.filename or "").suffix.lower() != ".pdf":
            raise HTTPException(400, "Expected CSV/XLSX review file and PDF source file")
        with TemporaryDirectory(prefix="agriintel-upload-") as directory:
            input_path = Path(directory) / ("review" + suffix)
            pdf_path = Path(directory) / "source.pdf"
            try:
                await _save_limited(review_file, input_path, MAX_CSV_XLSX_BYTES)
                await _save_limited(source_pdf, pdf_path, MAX_PDF_BYTES)
                run, already_imported = repository.persist_import(session, source_id=source_id,
                    pdf_path=pdf_path, input_path=input_path, retrieved_on=retrieved_on)
            except (ValueError, UnicodeError, BadZipFile, StopIteration, KeyError) as exc:
                session.rollback()
                raise HTTPException(400, "Import validation failed; check source fingerprint, file format and required columns") from exc
            except Exception:
                session.rollback()
                raise
        return {**schemas.ImportOut.model_validate(run).model_dump(), "already_imported": already_imported}

    return app


async def _save_limited(upload: UploadFile, destination: Path, maximum: int):
    size = 0
    with destination.open("wb") as output:
        while chunk := await upload.read(64 * 1024):
            size += len(chunk)
            if size > maximum:
                raise ValueError(f"Upload exceeds {maximum} bytes")
            output.write(chunk)
    if not size:
        raise ValueError("Upload is empty")


app = create_app()
