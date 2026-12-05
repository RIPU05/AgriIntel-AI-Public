"""Explicitly authorized persistence for market-arrival extraction candidates."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import date

from sqlalchemy import select

from . import models
from .market_arrival_extract import EXPECTED_SHA256, SOURCE_URL, MarketArrivalExtractionResult


@dataclass(frozen=True)
class MarketPersistenceResult:
    run: models.MarketArrivalImportRun
    already_imported: bool
    inserted_count: int
    skipped_count: int
    conflicting_count: int


def _logical_cell_key(candidate) -> str:
    return "|".join(
        str(value)
        for value in (
            candidate.source_id,
            candidate.reference_period,
            candidate.table_identifier,
            candidate.physical_pdf_page,
            candidate.row_locator,
            candidate.column_locator,
            candidate.statistical_measure,
        )
    )


def _claim_hash(candidate) -> str:
    payload = {
        "logical_cell_key": _logical_cell_key(candidate),
        "source_sha256": candidate.source_sha256,
        "original_numeric_value": candidate.original_numeric_value,
        "normalized_unit": candidate.normalized_unit,
    }
    return hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def _validate_result(result: MarketArrivalExtractionResult) -> None:
    if not result.candidates:
        raise ValueError("Cannot persist an empty market extraction")
    if result.source_sha256 != result.candidates[0].source_sha256:
        raise ValueError("Extraction source hash does not match candidate provenance")
    if result.source_id == "rajasthan_agricultural_statistics_2022_23" and result.source_sha256 != EXPECTED_SHA256:
        raise ValueError("Supported Rajasthan source fingerprint is invalid")
    for candidate in result.candidates:
        if candidate.source_id != result.source_id or candidate.source_sha256 != result.source_sha256:
            raise ValueError("Candidate source provenance does not match extraction")
        if candidate.reference_period != "2022-23" or candidate.original_measurement_unit != "In Quintals" or candidate.normalized_unit != "quintal":
            raise ValueError("Unsupported market-arrival period or unit")
        if candidate.statistical_measure != "market_arrivals":
            raise ValueError("Unsupported market statistical measure")
        if not candidate.row_locator or not candidate.column_locator:
            raise ValueError("Market candidate evidence locators are required")


def persist_market_arrivals(
    session,
    *,
    result: MarketArrivalExtractionResult,
    retrieved_on: date,
    authorize_persistence: bool = False,
    authorize_source_use: bool = False,
    input_sha256: str | None = None,
) -> MarketPersistenceResult:
    """Persist validated candidates only after both explicit gates are true."""
    if not authorize_persistence:
        raise PermissionError("Market persistence requires explicit authorization")
    if not authorize_source_use:
        raise PermissionError("Market persistence requires explicit source-use authorization")
    if not session.bind or session.bind.dialect.name != "sqlite":
        raise ValueError("Market persistence currently supports SQLite only")
    with session.bind.connect() as connection:
        installed = connection.exec_driver_sql(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='market_arrivals'"
        ).scalar() and connection.exec_driver_sql(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='market_arrival_import_runs'"
        ).scalar()
    if not installed:
        raise RuntimeError("Market schema is not installed; run the explicit market migration first")
    _validate_result(result)
    import_hash = input_sha256 or result.source_sha256

    with session.begin():
        existing_run = session.scalar(select(models.MarketArrivalImportRun).where(
            models.MarketArrivalImportRun.source_id == result.source_id,
            models.MarketArrivalImportRun.input_sha256 == import_hash,
        ))
        if existing_run is not None:
            return MarketPersistenceResult(existing_run, True, existing_run.inserted_count, existing_run.skipped_count, existing_run.conflicting_count)

        source = session.get(models.Source, result.source_id)
        if source is None:
            synthetic = result.source_id.startswith("synthetic")
            source = models.Source(
                id=result.source_id,
                title=(result.table_title if "synthetic" in result.table_title.lower() else f"Synthetic {result.table_title}") if synthetic else result.table_title,
                publisher="Fictional Agricultural Evidence Lab" if synthetic else "Directorate of Economics & Statistics, Rajasthan",
                original_url=f"https://synthetic.invalid/{result.source_id}" if synthetic else SOURCE_URL,
                publication_date=None,
                retrieval_date=retrieved_on,
                source_sha256=result.source_sha256,
                reference_period_notes=result.reference_period,
            )
            session.add(source)
        elif source.source_sha256 != result.source_sha256:
            raise ValueError("Stored source hash conflicts with extraction")

        run = models.MarketArrivalImportRun(
            source_id=result.source_id, input_sha256=import_hash,
            record_count=len(result.candidates), inserted_count=0,
            skipped_count=0, conflicting_count=0,
        )
        session.add(run)
        session.flush()
        inserted = skipped = conflicting = 0
        for candidate in result.candidates:
            claim_hash = _claim_hash(candidate)
            if session.scalar(select(models.MarketArrival.id).where(
                models.MarketArrival.source_id == result.source_id,
                models.MarketArrival.claim_sha256 == claim_hash,
            )) is not None:
                skipped += 1
                continue
            logical_key = _logical_cell_key(candidate)
            conflict = session.scalar(select(models.MarketArrival.id).where(
                models.MarketArrival.source_id == result.source_id,
                models.MarketArrival.logical_cell_key == logical_key,
                models.MarketArrival.claim_sha256 != claim_hash,
            )) is not None
            issues = list(candidate.quality_issues)
            if conflict:
                issues.append("conflicting_claim_at_same_logical_source_location")
                conflicting += 1
            session.add(models.MarketArrival(
                source_id=result.source_id, import_run_id=run.id,
                source_sha256=candidate.source_sha256, reference_period=candidate.reference_period,
                state=candidate.state, original_district_label=candidate.original_district_label,
                normalized_district_label=candidate.normalized_district_label,
                historical_geographic_scope=candidate.historical_geographic_scope,
                original_commodity_label=candidate.original_commodity_label,
                normalized_commodity_label=candidate.normalized_commodity_label,
                commodity_aggregation_level=candidate.commodity_aggregation_level,
                statistical_measure=candidate.statistical_measure,
                original_numeric_value=candidate.original_numeric_value,
                parsed_decimal_value=candidate.parsed_decimal_value,
                parsed_decimal_text=str(candidate.parsed_decimal_value) if candidate.parsed_decimal_value is not None else None,
                original_measurement_unit=candidate.original_measurement_unit,
                normalized_unit=candidate.normalized_unit,
                geographic_aggregation_level=candidate.geographic_aggregation_level,
                physical_pdf_page=candidate.physical_pdf_page, printed_page=candidate.printed_page,
                table_identifier=candidate.table_identifier, table_title=candidate.table_title,
                section_title=candidate.section_title, row_locator=candidate.row_locator,
                column_locator=candidate.column_locator, logical_cell_key=logical_key,
                raw_values={"candidate_id": candidate.candidate_id, "original_numeric_value": candidate.original_numeric_value},
                extraction_warnings=candidate.extraction_warnings, quality_issues=issues,
                review_status="needs_review" if candidate.extraction_warnings or conflict else "extracted",
                claim_sha256=claim_hash,
            ))
            inserted += 1
        run.inserted_count = inserted
        run.skipped_count = skipped
        run.conflicting_count = conflicting
        session.flush()
    return MarketPersistenceResult(run, False, inserted, skipped, conflicting)
