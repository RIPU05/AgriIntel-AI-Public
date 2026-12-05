"""Guarded, transactional persistence for synthetic infrastructure candidates."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from sqlalchemy import select

from . import models
from .infrastructure.cold_chain_projects import ColdChainExtractionResult
from .infrastructure.cold_storage_statistics import ColdStorageExtractionResult
from .infrastructure.warehouse_directory import WarehouseExtractionResult

_GENUINE_SOURCE_IDS = {
    "rswc_warehouse_contact_directory",
    "nhb_cold_storage_baseline_2013_14",
    "mofpi_cold_chain_projects_2026_10_27",
}
_MAX_DIGITS = 20
_MAX_SCALE = 4


@dataclass(frozen=True)
class InfrastructurePersistenceResult:
    run: models.InfrastructureImportRun
    already_imported: bool
    inserted_count: int
    skipped_count: int
    conflicting_count: int
    rejected_count: int


def _validate_decimal(value: Decimal | None, field: str) -> str | None:
    if value is None:
        return None
    normalized = format(value, "f")
    sign, digits, exponent = value.as_tuple()
    fractional = max(0, -exponent)
    significant = len(digits) + max(0, exponent)
    if fractional > _MAX_SCALE or significant > _MAX_DIGITS:
        raise ValueError(f"{field} exceeds supported Decimal precision ({_MAX_DIGITS}, {_MAX_SCALE})")
    return normalized


def _claim_hash(payload: dict) -> str:
    return hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def _synthetic_gate(source_id: str, source_sha256: str, *, authorize_source_use: bool) -> None:
    if not authorize_source_use:
        raise PermissionError("Infrastructure persistence requires explicit source-use authorization")
    if source_id in _GENUINE_SOURCE_IDS or not source_id.startswith("synthetic_"):
        raise PermissionError("Genuine infrastructure source identity is not authorized for persistence")
    if not source_sha256.startswith("synthetic"):
        raise PermissionError("Infrastructure persistence accepts only synthetic fixture provenance")


def _source(session, source_id: str, source_sha256: str, retrieved_on: date, *, title: str) -> models.Source:
    existing = session.get(models.Source, source_id)
    if existing:
        if existing.source_sha256 != source_sha256:
            raise ValueError("Stored synthetic source fingerprint conflicts with candidate provenance")
        return existing
    source = models.Source(id=source_id, title=title, publisher="Fictional Agricultural Evidence Lab",
        original_url=f"https://synthetic.invalid/{source_id}", publication_date=None,
        retrieval_date=retrieved_on, source_sha256=source_sha256,
        reference_period_notes="Fictional synthetic fixture; not a research source")
    session.add(source)
    return source


def _run(session, result, retrieved_on: date, input_sha256: str | None, *, title: str):
    _synthetic_gate(result.source_id, result.source_sha256, authorize_source_use=True)
    source = _source(session, result.source_id, result.source_sha256, retrieved_on, title=title)
    import_hash = input_sha256 or hashlib.sha256(result.model_dump_json().encode()).hexdigest()
    existing = session.scalar(select(models.InfrastructureImportRun).where(
        models.InfrastructureImportRun.source_id == result.source_id,
        models.InfrastructureImportRun.input_sha256 == import_hash))
    if existing:
        return existing, True
    run = models.InfrastructureImportRun(source_id=source.id, input_sha256=import_hash,
        record_count=len(result.candidates), inserted_count=0, skipped_count=0,
        conflicting_count=0, rejected_count=0)
    session.add(run)
    session.flush()
    return run, False


def persist_infrastructure_candidates(session, *, result, retrieved_on: date,
    authorize_persistence: bool = False, authorize_source_use: bool = False,
    input_sha256: str | None = None) -> InfrastructurePersistenceResult:
    """Persist one synthetic extraction result; all writes are one transaction."""
    if not authorize_persistence:
        raise PermissionError("Infrastructure persistence requires explicit authorization")
    if not session.bind or session.bind.dialect.name != "sqlite":
        raise ValueError("Infrastructure persistence currently supports SQLite only")
    required = {"infrastructure_import_runs", "infrastructure_warehouses",
                "infrastructure_cold_storage_statistics", "infrastructure_projects"}
    with session.bind.connect() as connection:
        tables = {row[0] for row in connection.exec_driver_sql("SELECT name FROM sqlite_master WHERE type='table'")}
    if not required <= tables:
        raise RuntimeError("Infrastructure schema is not installed; run the explicit infrastructure migration first")
    if not authorize_source_use:
        raise PermissionError("Infrastructure persistence requires explicit source-use authorization")
    _synthetic_gate(result.source_id, result.source_sha256, authorize_source_use=True)
    title = {WarehouseExtractionResult: "Synthetic warehouse directory",
             ColdStorageExtractionResult: "Synthetic cold-storage statistics",
             ColdChainExtractionResult: "Synthetic cold-chain projects"}.get(type(result), "Synthetic infrastructure evidence")
    with session.begin():
        run, already = _run(session, result, retrieved_on, input_sha256, title=title)
        if already:
            return InfrastructurePersistenceResult(run, True, run.inserted_count, run.skipped_count, run.conflicting_count, run.rejected_count)
        inserted = skipped = conflicting = rejected = 0
        for candidate in result.candidates:
            data = candidate.model_dump()
            if isinstance(result, WarehouseExtractionResult):
                logical = {"type": "warehouse", "row": data["source_row_number"], "location": data["normalized_warehouse_location"]}
                claim = _claim_hash({**logical, "source_sha256": result.source_sha256, "district": data["normalized_district_label"]})
                existing_claim = session.scalar(select(models.InfrastructureWarehouse.id).where(models.InfrastructureWarehouse.claim_sha256 == claim))
                if existing_claim:
                    skipped += 1; continue
                logical_conflict = session.scalar(select(models.InfrastructureWarehouse.id).where(models.InfrastructureWarehouse.source_id == result.source_id, models.InfrastructureWarehouse.source_row_number == data["source_row_number"], models.InfrastructureWarehouse.claim_sha256 != claim))
                issues = list(data["quality_issues"])
                if logical_conflict:
                    issues.append("conflicting_claim_at_same_source_row"); conflicting += 1
                session.add(models.InfrastructureWarehouse(**{k: data[k] for k in (
                    "source_id", "source_sha256", "source_row_number", "original_warehouse_location", "normalized_warehouse_location", "original_district_label", "normalized_district_label", "state", "facility_classification", "reference_date", "physical_pdf_page", "printed_page", "evidence_locator", "extraction_warnings", "review_status")}, import_run_id=run.id, quality_issues=issues, claim_sha256=claim))
            elif isinstance(result, ColdStorageExtractionResult):
                original = data["parsed_decimal_value"]
                parsed = _validate_decimal(original, "cold-storage value")
                logical = {"type": "cold_storage", "page": data["physical_pdf_page"], "row": data["row_locator"], "column": data["column_locator"]}
                claim = _claim_hash({**logical, "source_sha256": result.source_sha256, "value": data["original_numeric_value"]})
                if session.scalar(select(models.InfrastructureColdStorageStatistic.id).where(models.InfrastructureColdStorageStatistic.claim_sha256 == claim)):
                    skipped += 1; continue
                conflict = session.scalar(select(models.InfrastructureColdStorageStatistic.id).where(models.InfrastructureColdStorageStatistic.source_id == result.source_id, models.InfrastructureColdStorageStatistic.row_locator == data["row_locator"], models.InfrastructureColdStorageStatistic.column_locator == data["column_locator"], models.InfrastructureColdStorageStatistic.claim_sha256 != claim))
                issues = list(data["quality_issues"])
                if conflict:
                    issues.append("conflicting_claim_at_same_source_location"); conflicting += 1
                fields = {k: data[k] for k in ("source_id", "source_sha256", "reference_period", "state", "district", "geographic_aggregation_level", "facility_category", "statistical_measure", "original_numeric_value", "original_measurement_unit", "normalized_measurement_unit", "statistical_category_level", "physical_pdf_page", "printed_page", "table_section_locator", "row_locator", "column_locator", "extraction_warnings", "review_status")}
                session.add(models.InfrastructureColdStorageStatistic(**fields, import_run_id=run.id, parsed_decimal_text=parsed, quality_issues=issues, claim_sha256=claim))
            elif isinstance(result, ColdChainExtractionResult):
                cost = _validate_decimal(data["parsed_project_cost"], "project cost")
                grant = _validate_decimal(data["parsed_revised_grant"], "revised grant")
                logical = {"type": "project", "row": data["row_locator"]}
                claim = _claim_hash({**logical, "source_sha256": result.source_sha256, "project": data["original_project_name"], "status": data["original_reported_status"]})
                if session.scalar(select(models.InfrastructureProject.id).where(models.InfrastructureProject.claim_sha256 == claim)):
                    skipped += 1; continue
                fields = {k: data[k] for k in ("source_id", "source_sha256", "original_project_name", "official_project_identifier", "original_district_label", "normalized_district_label", "state", "original_project_category", "reference_date", "original_project_cost", "original_revised_grant", "original_monetary_unit", "normalized_monetary_unit", "original_reported_status", "normalized_project_status", "physical_pdf_page", "printed_page", "row_locator", "extraction_warnings", "quality_issues", "review_status")}
                session.add(models.InfrastructureProject(**fields, import_run_id=run.id, parsed_project_cost_text=cost, parsed_revised_grant_text=grant, claim_sha256=claim))
            else:
                rejected += 1
                continue
            inserted += 1
        run.inserted_count, run.skipped_count, run.conflicting_count, run.rejected_count = inserted, skipped, conflicting, rejected
        session.flush()
    return InfrastructurePersistenceResult(run, False, inserted, skipped, conflicting, rejected)
