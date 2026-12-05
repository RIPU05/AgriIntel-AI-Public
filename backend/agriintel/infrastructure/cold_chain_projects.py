"""Privacy-safe parser for fictional MoFPI cold-chain project rows."""

from __future__ import annotations

import csv
import io
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from .contracts import InfrastructureExtractionError, parse_decimal_value

SOURCE_ID = "mofpi_cold_chain_projects_2026_10_27"
# Fingerprint recorded by the 12D.4A local artifact audit. The 12D.4B brief
# repeats a different value; callers must still verify the supplied artifact.
EXPECTED_SHA256 = "23670FBD0867EA98A678477A345C535FA29FF5CA9E9FFE700339D76A57286EBF"
EXPECTED_PAGES = 27


class ColdChainProjectCandidate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    candidate_id: str
    source_id: str
    source_sha256: str
    original_project_name: str | None
    official_project_identifier: str | None
    original_district_label: str | None
    normalized_district_label: str | None
    state: str
    original_project_category: str
    reference_date: str
    original_project_cost: str | None
    parsed_project_cost: Decimal | None
    original_revised_grant: str | None
    parsed_revised_grant: Decimal | None
    original_monetary_unit: str
    normalized_monetary_unit: str
    original_reported_status: str | None
    normalized_project_status: Literal["completed", "under_implementation", "unknown"]
    physical_pdf_page: int
    printed_page: int | None
    row_locator: str
    extraction_warnings: list[str] = Field(default_factory=list)
    quality_issues: list[str] = Field(default_factory=list)
    review_status: Literal["extracted", "needs_review"]


class ColdChainExtractionResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_id: str
    source_sha256: str
    candidates: list[ColdChainProjectCandidate]
    reference_date: str
    quality_issues: list[str] = Field(default_factory=list)


def _normalize(value: str | None) -> str | None:
    normalized = " ".join((value or "").split())
    return normalized or None


def parse_cold_chain_projects_fixture(text: str, *, source_sha256: str = "synthetic", physical_page: int = 19, printed_page: int | None = None, reference_date: str = "2026-10-27") -> ColdChainExtractionResult:
    reader = csv.DictReader(io.StringIO(text), delimiter="|")
    required = {"row_number", "project_name", "district", "project_cost", "revised_grant", "status"}
    if not reader.fieldnames or not required <= set(reader.fieldnames):
        raise InfrastructureExtractionError("Cold-chain fixture is missing the audited project columns")
    candidates: list[ColdChainProjectCandidate] = []
    quality: list[str] = []
    seen_rows: set[str] = set()
    for row in reader:
        row_number = row["row_number"].strip()
        if row_number in seen_rows:
            quality.append(f"duplicate_source_row_number:{row_number}")
        seen_rows.add(row_number)
        cost, cost_issue = parse_decimal_value(row["project_cost"])
        grant, grant_issue = parse_decimal_value(row["revised_grant"])
        warnings = [issue for issue in (cost_issue, grant_issue) if issue]
        issues: list[str] = []
        status_original = row["status"].strip() or None
        status_key = (status_original or "").casefold()
        if status_key == "completed":
            status: Literal["completed", "under_implementation", "unknown"] = "completed"
        elif status_key == "under implementation":
            status = "under_implementation"
        else:
            status = "unknown"
            issues.append("unresolved_project_status")
        if not _normalize(row["project_name"]):
            issues.append("missing_project_name")
        if not _normalize(row["district"]):
            issues.append("missing_district_label")
        if cost is not None and cost < 0 or grant is not None and grant < 0:
            issues.append("negative_financial_value")
        quality.extend(f"row_{row_number}:{issue}" for issue in issues)
        review: Literal["extracted", "needs_review"] = "needs_review" if issues or warnings else "extracted"
        candidates.append(ColdChainProjectCandidate(
            candidate_id=f"cold-chain-project-row-{row_number}", source_id=SOURCE_ID, source_sha256=source_sha256,
            original_project_name=_normalize(row["project_name"]), official_project_identifier=_normalize(row.get("project_id")),
            original_district_label=_normalize(row["district"]), normalized_district_label=_normalize(row["district"]),
            state=_normalize(row.get("state")) or "Rajasthan", original_project_category=_normalize(row.get("category")) or "integrated cold chain",
            reference_date=reference_date, original_project_cost=row["project_cost"].strip() or None, parsed_project_cost=cost,
            original_revised_grant=row["revised_grant"].strip() or None, parsed_revised_grant=grant,
            original_monetary_unit="INR crore", normalized_monetary_unit="INR crore",
            original_reported_status=status_original, normalized_project_status=status,
            physical_pdf_page=physical_page, printed_page=printed_page,
            row_locator=f"physical PDF page {physical_page}, printed page {printed_page or 'not reported'}, synthetic project row {row_number}",
            extraction_warnings=warnings, quality_issues=issues, review_status=review,
        ))
    if not candidates:
        raise InfrastructureExtractionError("Cold-chain fixture contains no project rows")
    return ColdChainExtractionResult(source_id=SOURCE_ID, source_sha256=source_sha256, candidates=candidates, reference_date=reference_date, quality_issues=quality)
