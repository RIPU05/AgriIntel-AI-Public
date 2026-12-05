"""Privacy-safe parser for a bounded NHB historical statistics fixture."""

from __future__ import annotations

import csv
import io
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from .contracts import InfrastructureExtractionError, parse_decimal_value

SOURCE_ID = "nhb_cold_storage_baseline_2013_14"
EXPECTED_SHA256 = "AF0CE156CA044363D253D509B3E98854A65DA7A25BCEC04E2AF4D44C10ABD83E"
EXPECTED_PAGES = 368


class ColdStorageStatistic(BaseModel):
    model_config = ConfigDict(extra="forbid")

    candidate_id: str
    source_id: str
    source_sha256: str
    reference_period: str
    state: str
    district: str | None
    geographic_aggregation_level: Literal["state", "district"]
    facility_category: str
    statistical_measure: Literal["facility_count", "storage_capacity", "capacity_utilization", "temperature_category", "product_category"]
    original_numeric_value: str | None
    parsed_decimal_value: Decimal | None
    original_measurement_unit: str | None
    normalized_measurement_unit: str | None
    statistical_category_level: str | None
    physical_pdf_page: int
    printed_page: int | None
    table_section_locator: str
    row_locator: str
    column_locator: str
    extraction_warnings: list[str] = Field(default_factory=list)
    quality_issues: list[str] = Field(default_factory=list)
    review_status: Literal["extracted", "needs_review"]


class ColdStorageExtractionResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_id: str
    source_sha256: str
    candidates: list[ColdStorageStatistic]
    selected_physical_page: int
    selected_printed_page: int | None
    reference_period: str
    quality_issues: list[str] = Field(default_factory=list)


def parse_cold_storage_statistics_fixture(text: str, *, source_sha256: str = "synthetic", physical_page: int = 356, printed_page: int | None = 356) -> ColdStorageExtractionResult:
    """Parse explicit measure/unit rows; percentages and tonnes stay separate."""
    reader = csv.DictReader(io.StringIO(text), delimiter="|")
    required = {"measure", "category", "value", "unit", "category_level"}
    if not reader.fieldnames or not required <= set(reader.fieldnames):
        raise InfrastructureExtractionError("Cold-storage fixture is missing the audited measure columns")
    candidates: list[ColdStorageStatistic] = []
    quality: list[str] = []
    for index, row in enumerate(reader, start=1):
        measure = row["measure"].strip()
        value = row["value"].strip()
        parsed, issue = parse_decimal_value(value)
        warnings = [issue] if issue else []
        issues: list[str] = []
        allowed = {"facility_count", "storage_capacity", "capacity_utilization", "temperature_category", "product_category"}
        if measure not in allowed:
            raise InfrastructureExtractionError(f"Unsupported cold-storage measure: {measure!r}")
        if measure in {"facility_count", "storage_capacity", "capacity_utilization"} and not row["unit"].strip():
            issues.append("missing_measurement_unit")
        if measure == "capacity_utilization" and parsed is not None and not 0 <= parsed <= 100:
            issues.append("invalid_percentage")
        if parsed is not None and measure == "storage_capacity" and parsed < 0:
            issues.append("negative_storage_capacity")
        if issue:
            quality.append(f"row_{index}:{issue}")
        status: Literal["extracted", "needs_review"] = "needs_review" if issues or warnings else "extracted"
        candidates.append(ColdStorageStatistic(
            candidate_id=f"cold-storage-stat-p{physical_page}-r{index}", source_id=SOURCE_ID,
            source_sha256=source_sha256, reference_period=row.get("reference_period", "2013-14").strip() or "2013-14",
            state="Rajasthan", district=row.get("district", "").strip() or None,
            geographic_aggregation_level="district" if row.get("district", "").strip() else "state",
            facility_category=row["category"].strip(), statistical_measure=measure,
            original_numeric_value=value or None, parsed_decimal_value=parsed,
            original_measurement_unit=row["unit"].strip() or None,
            normalized_measurement_unit=row["unit"].strip() or None,
            statistical_category_level=row["category_level"].strip() or None,
            physical_pdf_page=physical_page, printed_page=printed_page,
            table_section_locator="Synthetic cold-storage fixture, state scope",
            row_locator=f"physical PDF page {physical_page}, source row {index} {measure}",
            column_locator=f"Synthetic cold-storage {measure} / {row['category_level'].strip()}",
            extraction_warnings=warnings, quality_issues=issues, review_status=status,
        ))
    if not candidates:
        raise InfrastructureExtractionError("Cold-storage fixture contains no statistic rows")
    return ColdStorageExtractionResult(source_id=SOURCE_ID, source_sha256=source_sha256, candidates=candidates, selected_physical_page=physical_page, selected_printed_page=printed_page, reference_period="2013-14", quality_issues=quality)
