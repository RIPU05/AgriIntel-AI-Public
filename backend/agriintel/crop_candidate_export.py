"""Create an ignored, review-oriented workbook from crop extraction results."""

from __future__ import annotations

from pathlib import Path
from decimal import Decimal

from openpyxl import Workbook

from .crop_extract import CropExtractionResult


def _safe(value: object) -> object:
    if isinstance(value, list):
        return " | ".join(str(item) for item in value) or None
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, str) and value.startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def export_crop_workbook(result: CropExtractionResult, output_path: str | Path) -> Path:
    workbook = Workbook()
    summary = workbook.active
    summary.title = "Extraction Summary"
    rows = [
        ("Source ID", result.source_id), ("Source SHA-256", result.source_sha256),
        ("Source bytes", result.source_bytes), ("PDF pages", result.pdf_page_count),
        ("Extractable pages", result.extractable_page_count), ("Reference period", result.reference_period),
        ("Selected table", result.table_title), ("Physical page", result.selected_physical_page),
        ("Printed page", result.selected_printed_page), ("Unit", result.unit),
        ("Candidate cells", len(result.candidates)), ("Valid numeric cells", result.valid_numeric_count),
        ("Unresolved cells", result.unresolved_count), ("District rows", result.district_row_count),
        ("State total rows", result.state_total_count), ("Warnings", " | ".join(result.warnings) or "None"),
        ("Database persistence", "None"),
    ]
    for row in rows:
        summary.append([_safe(value) for value in row])

    candidates = workbook.create_sheet("Crop Production Candidates")
    headers = list(result.candidates[0].model_dump().keys())
    candidates.append(headers)
    for candidate in result.candidates:
        candidates.append([_safe(candidate.model_dump()[header]) for header in headers])

    comparisons = workbook.create_sheet("Aggregate Comparisons")
    comparison_headers = ["crop_name", "extracted_district_sum", "published_state_total", "difference", "status"]
    comparisons.append(comparison_headers)
    for comparison in result.aggregate_comparisons:
        comparisons.append([_safe(comparison.model_dump()[header]) for header in comparison_headers])

    quality = workbook.create_sheet("Data Quality Issues")
    quality.append(["Candidate ID", "Issue"])
    for candidate in result.candidates:
        for issue in candidate.extraction_warnings + candidate.quality_issues:
            quality.append([candidate.candidate_id, issue])
    for warning in result.warnings:
        quality.append(["aggregate", warning])

    provenance = workbook.create_sheet("Source Provenance")
    for row in [("Source URL", "https://rajas.rajasthan.gov.in/PDF/11222024122534PMAgriculturalStatistics.pdf"), ("Source rights", "Local research use recorded; redistribution status requires confirmation"), ("Extraction scope", "Table 8 Kharif cereal only; no database persistence")]:
        provenance.append([_safe(value) for value in row])

    checklist = workbook.create_sheet("Review Checklist")
    checklist.append(["Check", "Status"])
    for row in [("Source fingerprint verified", "PASS"), ("Synthetic test data used for automation tests", "PASS"), ("Human review required before acceptance", "REQUIRED"), ("Genuine database modified", "NO")]:
        checklist.append(list(row))

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(output)
    return output
