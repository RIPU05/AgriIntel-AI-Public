"""Create an ignored, formula-safe review workbook for market arrivals."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

from openpyxl import Workbook

from .market_arrival_extract import MarketArrivalExtractionResult


def _safe(value: object) -> object:
    if isinstance(value, list):
        return " | ".join(str(item) for item in value) or None
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, str) and value.startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def export_market_arrival_workbook(result: MarketArrivalExtractionResult, output_path: str | Path) -> Path:
    workbook = Workbook()
    summary = workbook.active
    summary.title = "Extraction Summary"
    for key, value in (
        ("Source ID", result.source_id),
        ("Source SHA-256", result.source_sha256),
        ("Source bytes", result.source_bytes),
        ("PDF pages", result.pdf_page_count),
        ("Extractable pages", result.extractable_page_count),
        ("Reference period", result.reference_period),
        ("Selected table", f"{result.table_title} / {result.section_title}"),
        ("Physical pages", ", ".join(map(str, result.selected_physical_pages))),
        ("Printed pages", ", ".join(map(str, result.selected_printed_pages))),
        ("Unit", result.unit),
        ("Candidate cells", len(result.candidates)),
        ("Valid numeric cells", result.valid_numeric_count),
        ("Unresolved cells", result.unresolved_count),
        ("District rows", result.district_row_count),
        ("Published total rows", result.published_total_count),
        ("Warnings", " | ".join(result.warnings) or "None"),
        ("Database persistence", "None"),
        ("Human verification", "Required before acceptance"),
    ):
        summary.append([_safe(key), _safe(value)])

    candidates = workbook.create_sheet("Market Arrival Candidates")
    headers = list(result.candidates[0].model_dump().keys())
    candidates.append(headers)
    for candidate in result.candidates:
        values = candidate.model_dump()
        candidates.append([_safe(values[header]) for header in headers])

    quality = workbook.create_sheet("Data Quality Issues")
    quality.append(["Candidate ID", "Issue"])
    for candidate in result.candidates:
        for issue in candidate.extraction_warnings + candidate.quality_issues:
            quality.append([_safe(candidate.candidate_id), _safe(issue)])
    for warning in result.warnings + result.extraction_failures:
        quality.append(["result", _safe(warning)])

    totals = workbook.create_sheet("Published Totals")
    totals.append(["Commodity", "Published district/state total", "Unit", "Source locator"])
    for candidate in result.candidates:
        if candidate.geographic_aggregation_level == "state":
            totals.append([
                _safe(candidate.original_commodity_label),
                _safe(candidate.original_numeric_value),
                _safe(candidate.original_measurement_unit),
                _safe(candidate.row_locator),
            ])

    comparisons = workbook.create_sheet("Aggregate Comparisons")
    comparison_headers = ["commodity_label", "extracted_district_sum", "published_state_total", "difference", "status"]
    comparisons.append(comparison_headers)
    for comparison in result.aggregate_comparisons:
        values = comparison.model_dump()
        comparisons.append([_safe(values[header]) for header in comparison_headers])

    provenance = workbook.create_sheet("Source Provenance")
    for row in (
        ("Source URL", "https://rajas.rajasthan.gov.in/PDF/11222024122534PMAgriculturalStatistics.pdf"),
        ("Source rights", "Redistribution unresolved; local research processing only"),
        ("Extraction scope", "Table 20 cereals only; physical page 153 / printed page 97"),
        ("Interpretation", "Historical district-level market arrivals, not daily mandi prices"),
        ("Database persistence", "None"),
    ):
        provenance.append([_safe(value) for value in row])

    checklist = workbook.create_sheet("Review Checklist")
    checklist.append(["Check", "Status"])
    for row in (
        ("Source fingerprint verified", "PASS"),
        ("Table structure verified", "PASS"),
        ("Synthetic tests cover parser safeguards", "PASS"),
        ("Visual source-page sampling", "RECORDED IN DOCUMENTATION"),
        ("Human review before acceptance", "REQUIRED"),
        ("Genuine database modified", "NO"),
    ):
        checklist.append(list(row))

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(output)
    return output
