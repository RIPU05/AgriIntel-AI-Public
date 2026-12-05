"""Explicitly authorized persistence for crop extraction candidates."""

from __future__ import annotations

import hashlib
import json
from datetime import date

from sqlalchemy import select

from . import models
from .crop_extract import CropExtractionResult, SOURCE_URL


def _claim_hash(candidate) -> str:
    payload = {
        "source_id": candidate.source_id,
        "period": candidate.reference_period,
        "district": candidate.original_district_name,
        "crop": candidate.original_crop_name,
        "row_type": candidate.row_type,
        "value": candidate.original_numeric_value,
        "page": candidate.physical_pdf_page,
        "row": candidate.row_locator,
        "column": candidate.column_locator,
    }
    return hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def persist_crop_extraction(
    session,
    *,
    result: CropExtractionResult,
    retrieved_on: date,
    authorize_persistence: bool = False,
    authorize_source_use: bool = False,
):
    """Persist one verified extraction only when both explicit gates are true.

    No table creation, source download, normalization correction, or human
    verification is performed here. The caller owns the transaction boundary.
    """
    if not authorize_persistence:
        raise PermissionError("Crop persistence requires explicit authorization")
    if not authorize_source_use:
        raise PermissionError("Crop persistence requires explicit source-use authorization")
    if not result.candidates:
        raise ValueError("Cannot persist an empty crop extraction")
    if not session.bind or session.bind.dialect.name != "sqlite":
        raise ValueError("Crop persistence currently supports SQLite only")
    with session.bind.connect() as connection:
        installed = connection.exec_driver_sql(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='crop_statistics'"
        ).scalar()
    if not installed:
        raise RuntimeError("Crop schema is not installed; run the explicit crop migration first")
    if result.source_sha256 != result.candidates[0].source_sha256:
        raise ValueError("Extraction source hash does not match candidate provenance")

    with session.begin():
        existing_run = session.scalar(select(models.ImportRun).where(
            models.ImportRun.source_id == result.source_id,
            models.ImportRun.input_sha256 == result.source_sha256,
        ))
        if existing_run is not None:
            return existing_run, True
        source = session.get(models.Source, result.source_id)
        if source is None:
            synthetic = result.source_id.startswith("synthetic")
            source = models.Source(
                id=result.source_id,
                title=(result.table_title if "synthetic" in result.table_title.lower() else f"Synthetic {result.table_title}") if synthetic else result.table_title,
                publisher="Fictional Agricultural Evidence Lab" if synthetic else "Directorate of Economics & Statistics, Rajasthan",
                original_url=f"https://synthetic.invalid/{result.source_id}" if synthetic else SOURCE_URL,
                publication_date=None, retrieval_date=retrieved_on, source_sha256=result.source_sha256,
                reference_period_notes=result.reference_period,
            )
            session.add(source)
        elif source.source_sha256 != result.source_sha256:
            raise ValueError("Stored source hash conflicts with extraction")

        inserted = 0
        skipped = 0
        for candidate in result.candidates:
            claim_hash = _claim_hash(candidate)
            if session.scalar(select(models.CropStatistic.id).where(
                models.CropStatistic.source_id == result.source_id,
                models.CropStatistic.claim_sha256 == claim_hash,
            )) is not None:
                skipped += 1
                continue
            raw_values = {
                "original_numeric_value": candidate.original_numeric_value,
                "source_sha256": candidate.source_sha256,
                "candidate_id": candidate.candidate_id,
            }
            session.add(models.CropStatistic(
                source_id=result.source_id, state=candidate.state,
                original_district_name=candidate.original_district_name,
                normalized_district_name=candidate.normalized_district_name,
                original_crop_name=candidate.original_crop_name,
                normalized_crop_name=candidate.normalized_crop_name,
                season=candidate.season, statistical_measure=candidate.statistical_measure,
                reference_period=candidate.reference_period,
                original_numeric_value=candidate.original_numeric_value,
                parsed_numeric_value=candidate.parsed_numeric_value,
                original_unit=candidate.original_unit, normalized_unit=candidate.normalized_unit,
                physical_pdf_page=candidate.physical_pdf_page, printed_page=candidate.printed_page,
                table_identifier=candidate.table_identifier, table_title=candidate.table_title,
                row_locator=candidate.row_locator, column_locator=candidate.column_locator,
                row_type=candidate.row_type, raw_values=raw_values,
                quality_issues=candidate.quality_issues + candidate.extraction_warnings,
                review_status="needs_review" if candidate.extraction_warnings else "extracted",
                claim_sha256=claim_hash,
            ))
            inserted += 1
        run = models.ImportRun(
            source_id=result.source_id, input_sha256=result.source_sha256,
            record_count=len(result.candidates), inserted_count=inserted,
            skipped_count=skipped,
        )
        session.add(run)
        session.flush()
    return run, inserted == 0
