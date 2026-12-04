"""Local versioned FastAPI application."""

from contextlib import asynccontextmanager
from datetime import date, datetime, timezone
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import BadZipFile

from fastapi import Depends, FastAPI, File, Form, HTTPException, Query, Request, UploadFile
from fastapi.responses import JSONResponse, Response
from sqlalchemy import select

from . import imports as source_registry, models, reporting, repository, review, schemas
from . import document_preview
from .ai.evidence import EvidenceUnavailable
from .ai.provider import ProviderFailure
from .ai.research import ResearchQuery, ResearchQueryError, ResearchResponse, ResearchReadiness, answer as research_answer, readiness as research_readiness
from .ai.schemas import AnalysisRequest, AnalysisResponse, Readiness
from .ai.service import AIService
from .ai.validation import InvalidAnalysis
from .database import initialize, make_engine, needs_review_upgrade, session_factory

MAX_CSV_XLSX_BYTES = 10 * 1024 * 1024
MAX_PDF_BYTES = 20 * 1024 * 1024


def create_app(database_url: str | None = None, *, review_mode: str | None = None,
               ingestion_mode: str | None = None, export_mode: str | None = None,
               allow_test_client: bool = False, ai_provider=None, ai_enabled: bool | None = None) -> FastAPI:
    if ai_provider is not None and not allow_test_client:
        raise ValueError("AI provider injection is available only to isolated tests")
    engine = make_engine(database_url)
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

    @asynccontextmanager
    async def lifespan(app):
        initialize(engine)
        yield
        engine.dispose()

    app = FastAPI(title="AgriIntel AI local research API", lifespan=lifespan)
    app.state.engine = engine
    app.state.ai_service = ai_service

    @app.middleware("http")
    async def reject_unready_import_before_body(request: Request, call_next):
        if request.method == "POST" and request.url.path == "/api/v1/imports":
            client_host = request.client.host if request.client else ""
            local_client = client_host in {"127.0.0.1", "::1"} or (allow_test_client and client_host == "testclient")
            if import_mode != "local" or (not ingestion_copy and not allow_test_client) or not local_client or needs_review_upgrade(engine):
                return JSONResponse({"detail": "Ingestion unavailable; inspect ingestion readiness"}, status_code=503)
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
    def ai_research_readiness():
        return research_readiness()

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
            "reviewer_identity": "self_reported",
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
                action=request.action, reviewer=request.reviewer, reason=request.reason,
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
