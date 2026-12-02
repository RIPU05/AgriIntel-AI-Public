"""Local versioned FastAPI application."""

from contextlib import asynccontextmanager
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import BadZipFile

from fastapi import Depends, FastAPI, File, Form, HTTPException, Query, UploadFile
from sqlalchemy import select

from . import models, repository, schemas
from .database import initialize, make_engine, session_factory

MAX_CSV_XLSX_BYTES = 10 * 1024 * 1024
MAX_PDF_BYTES = 20 * 1024 * 1024


def create_app(database_url: str | None = None) -> FastAPI:
    engine = make_engine(database_url)
    sessions = session_factory(engine)

    @asynccontextmanager
    async def lifespan(app):
        initialize(engine)
        yield
        engine.dispose()

    app = FastAPI(title="AgriIntel AI local research API", lifespan=lifespan)
    app.state.engine = engine

    def get_session():
        with sessions() as session:
            yield session

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.get("/api/v1/sources", response_model=list[schemas.SourceOut])
    def sources(session=Depends(get_session)):
        return session.scalars(select(models.Source).order_by(models.Source.id)).all()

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

    @app.get("/api/v1/imports", response_model=list[schemas.ImportOut])
    def imports(session=Depends(get_session)):
        return session.scalars(select(models.ImportRun).order_by(models.ImportRun.id)).all()

    @app.get("/api/v1/imports/{import_id}", response_model=schemas.ImportOut)
    def import_run(import_id: int, session=Depends(get_session)):
        result = session.get(models.ImportRun, import_id)
        if result is None:
            raise HTTPException(404, "Import not found")
        return result

    @app.post("/api/v1/imports", response_model=schemas.ImportOut, status_code=201)
    async def upload_import(source_id: str = Form(...), retrieved_on: date = Form(...),
                            review_file: UploadFile = File(...), source_pdf: UploadFile = File(...),
                            session=Depends(get_session)):
        suffix = Path(review_file.filename or "").suffix.lower()
        if suffix not in {".csv", ".xlsx"} or Path(source_pdf.filename or "").suffix.lower() != ".pdf":
            raise HTTPException(400, "Expected CSV/XLSX review file and PDF source file")
        with TemporaryDirectory(prefix="agriintel-upload-") as directory:
            input_path = Path(directory) / ("review" + suffix)
            pdf_path = Path(directory) / "source.pdf"
            try:
                await _save_limited(review_file, input_path, MAX_CSV_XLSX_BYTES)
                await _save_limited(source_pdf, pdf_path, MAX_PDF_BYTES)
                run, _ = repository.persist_import(session, source_id=source_id,
                    pdf_path=pdf_path, input_path=input_path, retrieved_on=retrieved_on)
            except (ValueError, UnicodeError, BadZipFile, StopIteration, KeyError) as exc:
                session.rollback()
                raise HTTPException(400, "Invalid import: " + str(exc)) from exc
            except Exception:
                session.rollback()
                raise
        return run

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
