"""Source-specific, provenance-preserving extraction for Rajasthan crop production."""

from __future__ import annotations

import hashlib
import re
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field
from pypdf import PdfReader

SOURCE_ID = "rajasthan_agricultural_statistics_2022_23"
SOURCE_URL = "https://rajas.rajasthan.gov.in/PDF/11222024122534PMAgriculturalStatistics.pdf"
EXPECTED_SHA256 = "BADFE9FBE581C43288178A6A1FD331C7CE8DAA3735628F3FC27AD871227B69E9"
REFERENCE_PERIOD = "2022-23"
PHYSICAL_PAGE = 105
PRINTED_PAGE = 57
TABLE_ID = "table_8_kharif_cereal"
TABLE_TITLE = "CROPWISE PRODUCTION (2022-23) — KHARIF CEREAL"
UNIT = "M.T."
CROP_COLUMNS = ("RICE", "JOWAR", "BAJRA", "MAIZE", "SMALL MILLETS", "TOTAL")


class CropExtractionError(ValueError):
    """Raised when the expected source structure or fingerprint is not present."""


class CropCandidate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    candidate_id: str
    source_id: str
    source_sha256: str
    reference_period: str
    state: str
    original_district_name: str
    normalized_district_name: str
    original_crop_name: str
    normalized_crop_name: str
    season: Literal["KHARIF"]
    statistical_measure: Literal["production"]
    original_numeric_value: str | None
    parsed_numeric_value: Decimal | None
    original_unit: str | None
    normalized_unit: str | None
    physical_pdf_page: int
    printed_page: int | None
    table_identifier: str
    table_title: str
    row_locator: str
    column_locator: str
    row_type: Literal["district", "state_total"]
    extraction_warnings: list[str] = Field(default_factory=list)
    quality_issues: list[str] = Field(default_factory=list)


class AggregateComparison(BaseModel):
    model_config = ConfigDict(extra="forbid")

    crop_name: str
    extracted_district_sum: Decimal
    published_state_total: Decimal
    difference: Decimal
    status: Literal["match", "discrepancy"]


class CropExtractionResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_id: str
    source_path: str
    source_sha256: str
    source_bytes: int
    pdf_page_count: int
    extractable_page_count: int
    reference_period: str
    selected_physical_page: int
    selected_printed_page: int
    table_identifier: str
    table_title: str
    unit: str
    candidates: list[CropCandidate]
    aggregate_comparisons: list[AggregateComparison]
    warnings: list[str] = Field(default_factory=list)
    district_row_count: int
    state_total_count: int
    valid_numeric_count: int
    unresolved_count: int


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def _parse_number(value: str) -> tuple[Decimal | None, list[str]]:
    value = value.strip()
    if value in {"", "-", "—", "–", "...", "NA", "N/A", "NE"}:
        return None, ["missing_or_unresolved_numeric_value"]
    try:
        parsed = Decimal(value.replace(",", ""))
    except InvalidOperation as exc:
        raise CropExtractionError(f"Unparseable numeric value: {value!r}") from exc
    warnings: list[str] = []
    if parsed < 0:
        warnings.append("negative_production_value")
    return parsed, warnings


def _normalize_name(value: str) -> str:
    return " ".join(value.split())


def parse_kharif_cereal_page(text: str, *, physical_page: int = PHYSICAL_PAGE, source_sha256: str = "synthetic") -> list[CropCandidate]:
    """Parse only the verified Table 8 Kharif cereal layout."""
    normalized = " ".join(text.split())
    required = ("TABLE : 8", "(IN M.T.)", "CROPWISE PRODUCTION", "KHARIF CEREAL")
    if any(part not in normalized for part in required):
        raise CropExtractionError("Selected page does not contain the expected Table 8 Kharif cereal header")
    header = re.search(r"RICE\s+JOWAR\s+BAJRA\s+MAIZE\s+SMALL\s+(?:MILLETS\s+)?TOTAL|RICE\s+JOWAR\s+BAJRA\s+MAIZE\s+SMALL\s+TOTAL\s+MILLETS", normalized)
    if not header:
        raise CropExtractionError("Selected page is missing the expected crop columns")

    candidates: list[CropCandidate] = []
    district_rows: set[int] = set()
    state_seen = False
    for raw_line in text.splitlines():
        line = " ".join(raw_line.split())
        if not line:
            continue
        match = re.match(r"^(\d+)\s+(.+?)\s+([\d,.-]+|—|–|\.\.\.|NA|N/A|NE)\s+([\d,.-]+|—|–|\.\.\.|NA|N/A|NE)\s+([\d,.-]+|—|–|\.\.\.|NA|N/A|NE)\s+([\d,.-]+|—|–|\.\.\.|NA|N/A|NE)\s+([\d,.-]+|—|–|\.\.\.|NA|N/A|NE)\s+([\d,.-]+|—|–|\.\.\.|NA|N/A|NE)$", line)
        state_match = re.match(r"^RAJ\.\s+STATE\s+(.+)$", line)
        if match:
            row_number = int(match.group(1))
            if row_number in district_rows:
                raise CropExtractionError(f"Duplicate district row number: {row_number}")
            district_rows.add(row_number)
            district = _normalize_name(match.group(2))
            values = match.groups()[2:]
            row_type: Literal["district", "state_total"] = "district"
        elif state_match:
            if state_seen:
                raise CropExtractionError("Duplicate RAJ. STATE row")
            state_seen = True
            district = "RAJ. STATE"
            values = tuple(state_match.group(1).split())
            if len(values) != len(CROP_COLUMNS):
                raise CropExtractionError("RAJ. STATE row has an unexpected column count")
            row_type = "state_total"
            row_number = 0
        else:
            continue
        for crop_name, original in zip(CROP_COLUMNS, values):
            parsed, warnings = _parse_number(original)
            candidates.append(CropCandidate(
                candidate_id=f"crop-prod-{REFERENCE_PERIOD}-p{physical_page}-r{row_number}-{crop_name.lower().replace(' ', '-')}",
                source_id=SOURCE_ID, source_sha256=source_sha256, reference_period=REFERENCE_PERIOD,
                state="Rajasthan", original_district_name=district,
                normalized_district_name=_normalize_name(district), original_crop_name=crop_name,
                normalized_crop_name=crop_name.lower().replace(" ", "_"), season="KHARIF",
                statistical_measure="production", original_numeric_value=original,
                parsed_numeric_value=parsed, original_unit=UNIT if parsed is not None else UNIT,
                normalized_unit="metric_tonne" if parsed is not None else "metric_tonne",
                physical_pdf_page=physical_page, printed_page=PRINTED_PAGE,
                table_identifier=TABLE_ID, table_title=TABLE_TITLE,
                row_locator=f"physical PDF page {physical_page}, printed page {PRINTED_PAGE}, row {row_number} {district}",
                column_locator=f"Table 8 column {crop_name}", row_type=row_type,
                extraction_warnings=warnings,
            ))
    if len(district_rows) != 33 or not state_seen:
        raise CropExtractionError(f"Expected 33 district rows and one state total; found {len(district_rows)} and {state_seen}")
    return candidates


def extract_crop_production(path: str | Path) -> CropExtractionResult:
    source_path = Path(path)
    if not source_path.is_file():
        raise CropExtractionError(f"Source file does not exist: {source_path}")
    source_hash = _sha256(source_path)
    if source_hash != EXPECTED_SHA256:
        raise CropExtractionError(f"Source SHA-256 mismatch: expected {EXPECTED_SHA256}, got {source_hash}")
    reader = PdfReader(str(source_path))
    texts = [page.extract_text() or "" for page in reader.pages]
    matches = [index for index, text in enumerate(texts, start=1) if all(part in " ".join(text.split()) for part in ("TABLE : 8", "(IN M.T.)", "KHARIF CEREAL"))]
    if matches != [PHYSICAL_PAGE]:
        raise CropExtractionError(f"Expected selected table on physical page {PHYSICAL_PAGE}; found {matches}")
    candidates = parse_kharif_cereal_page(texts[PHYSICAL_PAGE - 1], physical_page=PHYSICAL_PAGE, source_sha256=source_hash)
    district = [candidate for candidate in candidates if candidate.row_type == "district"]
    state_total = [candidate for candidate in candidates if candidate.row_type == "state_total"]
    warnings: list[str] = []
    comparisons: list[AggregateComparison] = []
    for crop in CROP_COLUMNS:
        district_values = [candidate.parsed_numeric_value for candidate in district if candidate.original_crop_name == crop]
        total_value = next(candidate.parsed_numeric_value for candidate in state_total if candidate.original_crop_name == crop)
        if any(value is None for value in district_values) or total_value is None:
            continue
        extracted = sum((value for value in district_values if value is not None), Decimal(0))
        difference = total_value - extracted
        status: Literal["match", "discrepancy"] = "match" if difference == 0 else "discrepancy"
        if status == "discrepancy":
            warnings.append(f"published_state_total_discrepancy:{crop}:{difference}")
        comparisons.append(AggregateComparison(crop_name=crop, extracted_district_sum=extracted, published_state_total=total_value, difference=difference, status=status))
    return CropExtractionResult(
        source_id=SOURCE_ID, source_path=str(source_path), source_sha256=source_hash,
        source_bytes=source_path.stat().st_size, pdf_page_count=len(reader.pages),
        extractable_page_count=sum(bool(text.strip()) for text in texts), reference_period=REFERENCE_PERIOD,
        selected_physical_page=PHYSICAL_PAGE, selected_printed_page=PRINTED_PAGE,
        table_identifier=TABLE_ID, table_title=TABLE_TITLE, unit=UNIT, candidates=candidates,
        aggregate_comparisons=comparisons, warnings=warnings, district_row_count=len({candidate.original_district_name for candidate in district}),
        state_total_count=len({candidate.original_district_name for candidate in state_total}),
        valid_numeric_count=sum(candidate.parsed_numeric_value is not None for candidate in candidates),
        unresolved_count=sum(candidate.parsed_numeric_value is None for candidate in candidates),
    )
