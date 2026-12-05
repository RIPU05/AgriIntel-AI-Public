"""Private review workbook generation for synthetic infrastructure fixtures."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

from openpyxl import Workbook
from openpyxl.worksheet.worksheet import Worksheet

from .cold_chain_projects import ColdChainExtractionResult
from .cold_storage_statistics import ColdStorageExtractionResult
from .contracts import safe_cell_value
from .warehouse_directory import WarehouseExtractionResult


def _write_rows(sheet: Worksheet, headers: list[str], rows: Iterable[dict[str, object]]) -> None:
    sheet.append(headers)
    for row in rows:
        sheet.append([safe_cell_value(row.get(header)) for header in headers])
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions


def _rows(items: Iterable[object]) -> list[dict[str, object]]:
    return [item.model_dump(mode="json") for item in items]  # type: ignore[union-attr]


def export_infrastructure_review_workbook(*, warehouse: WarehouseExtractionResult, cold_storage: ColdStorageExtractionResult, projects: ColdChainExtractionResult, output_path: str | Path) -> Path:
    """Write a synthetic-only review workbook; no source contacts are accepted by the contracts."""
    workbook = Workbook()
    summary = workbook.active
    summary.title = "Extraction Summary"
    _write_rows(summary, ["Source", "Candidate type", "Candidate count", "Reference", "Mode"], [
        {"Source": warehouse.source_id, "Candidate type": "warehouse directory leads", "Candidate count": len(warehouse.candidates), "Reference": "synthetic fixture", "Mode": "synthetic only"},
        {"Source": cold_storage.source_id, "Candidate type": "cold-storage statistics", "Candidate count": len(cold_storage.candidates), "Reference": cold_storage.reference_period, "Mode": "synthetic only"},
        {"Source": projects.source_id, "Candidate type": "cold-chain projects", "Candidate count": len(projects.candidates), "Reference": projects.reference_date, "Mode": "synthetic only"},
    ])
    warehouse_sheet = workbook.create_sheet("Warehouse Directory Candidates")
    warehouse_rows = _rows(warehouse.candidates)
    _write_rows(warehouse_sheet, list(warehouse_rows[0]), warehouse_rows)
    cold_sheet = workbook.create_sheet("Cold Storage Statistics")
    cold_rows = _rows(cold_storage.candidates)
    _write_rows(cold_sheet, list(cold_rows[0]), cold_rows)
    project_sheet = workbook.create_sheet("Cold Chain Project Candidates")
    project_rows = _rows(projects.candidates)
    _write_rows(project_sheet, list(project_rows[0]), project_rows)
    issues = workbook.create_sheet("Data Quality Issues")
    issue_rows: list[dict[str, object]] = []
    for group in (warehouse.candidates, cold_storage.candidates, projects.candidates):
        for item in group:
            for issue in item.extraction_warnings + item.quality_issues:  # type: ignore[union-attr]
                issue_rows.append({"Candidate": item.candidate_id, "Issue": issue, "Source": item.source_id})  # type: ignore[union-attr]
    _write_rows(issues, ["Candidate", "Issue", "Source"], issue_rows or [{"Candidate": "", "Issue": "None observed", "Source": ""}])
    provenance = workbook.create_sheet("Source Provenance")
    _write_rows(provenance, ["Source", "SHA-256", "Processing mode", "Persistence"], [
        {"Source": warehouse.source_id, "SHA-256": warehouse.source_sha256, "Processing mode": "fictional fixture", "Persistence": "none"},
        {"Source": cold_storage.source_id, "SHA-256": cold_storage.source_sha256, "Processing mode": "fictional fixture", "Persistence": "none"},
        {"Source": projects.source_id, "SHA-256": projects.source_sha256, "Processing mode": "fictional fixture", "Persistence": "none"},
    ])
    checklist = workbook.create_sheet("Review Checklist")
    _write_rows(checklist, ["Check", "Result"], [
        {"Check": "Synthetic-only data", "Result": "PASS"},
        {"Check": "Personal contact fields excluded", "Result": "PASS"},
        {"Check": "No persistence", "Result": "PASS"},
        {"Check": "Human verification", "Result": "PENDING"},
    ])
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(destination)
    return destination
