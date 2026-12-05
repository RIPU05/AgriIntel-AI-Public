"""Privacy-minimized RSWC warehouse-directory candidate parser.

The parser accepts an audited, pipe-delimited representation for tests and
review tooling. It deliberately does not parse or retain contact columns.
"""

from __future__ import annotations

import csv
import io
import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from .contracts import InfrastructureExtractionError

SOURCE_ID = "rswc_warehouse_contact_directory"
EXPECTED_SHA256 = "CD8F50A5078D61332A0F4D503657110780E4BFC2B78E7EC7B02398B8CF8B6E6A"
EXPECTED_PAGES = 3


class WarehouseCandidate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    candidate_id: str
    source_id: str
    source_sha256: str
    source_row_number: int
    original_warehouse_location: str | None
    normalized_warehouse_location: str | None
    original_district_label: str | None
    normalized_district_label: str | None
    state: str
    facility_classification: Literal["warehouse", "warehouse_lead"]
    reference_date: str | None
    physical_pdf_page: int
    printed_page: int | None
    evidence_locator: str
    extraction_warnings: list[str] = Field(default_factory=list)
    quality_issues: list[str] = Field(default_factory=list)
    review_status: Literal["extracted", "needs_review"]


class WarehouseExtractionResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_id: str
    source_sha256: str
    candidates: list[WarehouseCandidate]
    source_row_count: int
    repeated_header_count: int
    quality_issues: list[str] = Field(default_factory=list)


def _normalize(value: str | None) -> str | None:
    normalized = " ".join((value or "").split())
    return normalized or None


def _is_header(row: list[str]) -> bool:
    joined = " ".join(cell.strip().lower() for cell in row)
    return "district" in joined and "location" in joined and "warehouse" in joined


def parse_warehouse_directory_fixture(text: str, *, source_sha256: str = "synthetic", physical_page: int = 1, printed_page: int | None = None, reference_date: str | None = None) -> WarehouseExtractionResult:
    """Parse fictional rows using only the allowlisted non-contact columns."""
    reader = csv.reader(io.StringIO(text), delimiter="|")
    candidates: list[WarehouseCandidate] = []
    current_district: str | None = None
    seen_rows: set[int] = set()
    repeated_headers = 0
    quality_issues: list[str] = []
    for raw in reader:
        row = [cell.strip() for cell in raw]
        if not row or not any(row):
            continue
        if _is_header(row):
            repeated_headers += 1
            continue
        if len(row) < 3:
            raise InfrastructureExtractionError("Warehouse fixture row has fewer than row number, district and location")
        if not re.fullmatch(r"\d+\.?", row[0]):
            continue
        row_number = int(row[0].rstrip("."))
        district = _normalize(row[1]) or current_district
        location = _normalize(row[2])
        warnings: list[str] = []
        issues: list[str] = []
        if row_number in seen_rows:
            issues.append("duplicate_source_row_number")
            quality_issues.append(f"duplicate_source_row_number:{row_number}")
        seen_rows.add(row_number)
        if district is None:
            issues.append("missing_district_label")
        if location is None:
            issues.append("missing_warehouse_location")
        if row_number and row_number != len(seen_rows):
            warnings.append("source_row_sequence_requires_review")
        current_district = district or current_district
        status: Literal["extracted", "needs_review"] = "needs_review" if issues or warnings else "extracted"
        candidates.append(WarehouseCandidate(
            candidate_id=f"warehouse-lead-row-{row_number}", source_id=SOURCE_ID, source_sha256=source_sha256,
            source_row_number=row_number, original_warehouse_location=location,
            normalized_warehouse_location=location, original_district_label=district,
            normalized_district_label=_normalize(district), state="Rajasthan",
            facility_classification="warehouse_lead", reference_date=reference_date,
            physical_pdf_page=physical_page, printed_page=printed_page,
            evidence_locator=f"physical PDF page {physical_page}, printed page {printed_page or 'not reported'}, source row {row_number}",
            extraction_warnings=warnings, quality_issues=issues, review_status=status,
        ))
    if not candidates:
        raise InfrastructureExtractionError("Warehouse fixture contains no numbered directory rows")
    return WarehouseExtractionResult(source_id=SOURCE_ID, source_sha256=source_sha256, candidates=candidates, source_row_count=len(candidates), repeated_header_count=repeated_headers, quality_issues=quality_issues)
