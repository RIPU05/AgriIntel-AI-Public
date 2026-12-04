"""Source-specific extraction for the verified Table 20 cereals section.

This module deliberately does not generalize PDF table extraction.  It accepts
only the fingerprint and layout audited for Rajasthan Agricultural Statistics
2022-23, Table 20, cereals, physical page 153 / printed page 97.
"""

from __future__ import annotations

import hashlib
import re
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Literal, Sequence

from pydantic import BaseModel, ConfigDict, Field
from pypdf import PdfReader

SOURCE_ID = "rajasthan_agricultural_statistics_2022_23"
SOURCE_URL = "https://rajas.rajasthan.gov.in/PDF/11222024122534PMAgriculturalStatistics.pdf"
EXPECTED_SHA256 = "BADFE9FBE581C43288178A6A1FD331C7CE8DAA3735628F3FC27AD871227B69E9"
REFERENCE_PERIOD = "2022-23"
TABLE_ID = "table_20_cereals"
TABLE_TITLE = "MARKET ARRIVALS OF AGRICULTURAL PRODUCE"
SECTION_TITLE = "CEREALS"
UNIT = "In Quintals"
NORMALIZED_UNIT = "quintal"
PHYSICAL_PAGE = 153
PRINTED_PAGE = 97
DISTRICT_COUNT = 33
COMMODITY_COLUMNS = ("WHEAT", "BARLEY", "JOWAR", "BAJRA", "MAIZE", "RICE", "TOTAL")
_UNRESOLVED = {"", "-", "—", "–", "...", "NA", "N/A", "NE"}


class MarketArrivalExtractionError(ValueError):
    """Raised when the audited source fingerprint or table layout is absent."""


class MarketArrivalCandidate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    candidate_id: str
    source_id: str
    source_sha256: str
    reference_period: str
    state: str
    original_district_label: str
    normalized_district_label: str
    historical_geographic_scope: str
    original_commodity_label: str
    normalized_commodity_label: str
    commodity_aggregation_level: Literal["individual", "published_total"]
    statistical_measure: Literal["market_arrivals"]
    original_numeric_value: str | None
    parsed_decimal_value: Decimal | None
    original_measurement_unit: str | None
    normalized_unit: str | None
    geographic_aggregation_level: Literal["district", "state"]
    table_identifier: str
    table_title: str
    section_title: str
    physical_pdf_page: int
    printed_page: int
    row_locator: str
    column_locator: str
    extraction_warnings: list[str] = Field(default_factory=list)
    quality_issues: list[str] = Field(default_factory=list)


class AggregateComparison(BaseModel):
    model_config = ConfigDict(extra="forbid")

    commodity_label: str
    extracted_district_sum: Decimal
    published_state_total: Decimal
    difference: Decimal
    status: Literal["match", "discrepancy"]


class MarketArrivalExtractionResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_id: str
    source_path: str
    source_sha256: str
    source_bytes: int
    pdf_page_count: int
    extractable_page_count: int
    reference_period: str
    table_identifier: str
    table_title: str
    section_title: str
    selected_physical_pages: list[int]
    selected_printed_pages: list[int]
    unit: str
    candidates: list[MarketArrivalCandidate]
    aggregate_comparisons: list[AggregateComparison]
    warnings: list[str] = Field(default_factory=list)
    extraction_failures: list[str] = Field(default_factory=list)
    district_row_count: int
    published_total_count: int
    valid_numeric_count: int
    unresolved_count: int


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def _normalize_label(value: str) -> str:
    return " ".join(value.split())


def _parse_numeric(value: str) -> tuple[Decimal | None, list[str]]:
    original = value.strip()
    if original in _UNRESOLVED or original.upper() in _UNRESOLVED:
        return None, ["missing_or_unresolved_numeric_value"]
    try:
        return Decimal(original.replace(",", "")), []
    except InvalidOperation as exc:
        raise MarketArrivalExtractionError(f"Unparseable numeric value: {original!r}") from exc


def _header(text: str) -> tuple[str, ...] | None:
    normalized = " ".join(text.split()).upper()
    expected = "DISTRICT WHEAT BARLEY JOWAR BAJRA MAIZE RICE TOTAL"
    if expected in normalized:
        return COMMODITY_COLUMNS
    return None


def _candidate(
    *,
    row_number: int,
    district: str,
    commodity: str,
    original: str,
    row_type: Literal["district", "state"],
    physical_page: int,
    printed_page: int,
    source_sha256: str,
) -> MarketArrivalCandidate:
    parsed, warnings = _parse_numeric(original)
    is_total = row_type == "state"
    return MarketArrivalCandidate(
        candidate_id=f"market-arrival-{REFERENCE_PERIOD}-p{physical_page}-r{row_number}-{commodity.lower()}",
        source_id=SOURCE_ID,
        source_sha256=source_sha256,
        reference_period=REFERENCE_PERIOD,
        state="Rajasthan",
        original_district_label=district,
        normalized_district_label=_normalize_label(district),
        historical_geographic_scope="Rajasthan district labels as published for 2022-23",
        original_commodity_label=commodity,
        normalized_commodity_label=commodity.lower().replace(" ", "_"),
        commodity_aggregation_level="published_total" if is_total else ("published_total" if commodity == "TOTAL" else "individual"),
        statistical_measure="market_arrivals",
        original_numeric_value=original.strip() or None,
        parsed_decimal_value=parsed,
        original_measurement_unit=UNIT,
        normalized_unit=NORMALIZED_UNIT,
        geographic_aggregation_level="state" if is_total else "district",
        table_identifier=TABLE_ID,
        table_title=TABLE_TITLE,
        section_title=SECTION_TITLE,
        physical_pdf_page=physical_page,
        printed_page=printed_page,
        row_locator=f"physical PDF page {physical_page}, printed page {printed_page}, row {row_number} {district}",
        column_locator=f"Table 20 {SECTION_TITLE} column {commodity}",
        extraction_warnings=warnings,
    )


def parse_cereals_page(
    text: str,
    *,
    physical_page: int = PHYSICAL_PAGE,
    printed_page: int = PRINTED_PAGE,
    source_sha256: str = "synthetic",
) -> list[MarketArrivalCandidate]:
    """Parse only the complete audited Table 20 cereals page layout."""
    normalized = " ".join(text.split()).upper()
    for required in ("TABLE - 20", TABLE_TITLE, REFERENCE_PERIOD, "(IN QUINTALS)", SECTION_TITLE):
        if required not in normalized:
            raise MarketArrivalExtractionError(f"Selected page is missing expected Table 20 cereals marker: {required}")
    if _header(text) != COMMODITY_COLUMNS:
        raise MarketArrivalExtractionError("Selected page has an unsupported Table 20 cereals column structure")

    token = r"(?:-?[0-9][0-9,]*(?:\.[0-9]+)?|—|–|-|\.\.\.|NA|N/A|NE)"
    row_pattern = re.compile(rf"^\s*(\d+)\.\s*(.+?)\s+({token}(?:\s+{token}){{6}})\s*$", re.IGNORECASE)
    total_pattern = re.compile(rf"^\s*RAJ\.\s+STATE\s+({token}(?:\s+{token}){{6}})\s*$", re.IGNORECASE)
    candidates: list[MarketArrivalCandidate] = []
    row_numbers: set[int] = set()
    state_seen = False
    for raw_line in text.splitlines():
        line = " ".join(raw_line.split())
        match = row_pattern.match(line)
        total = total_pattern.match(line)
        if match:
            row_number = int(match.group(1))
            if row_number in row_numbers:
                raise MarketArrivalExtractionError(f"Duplicate district row number: {row_number}")
            row_numbers.add(row_number)
            district = _normalize_label(match.group(2))
            values = match.group(3).split()
            row_type: Literal["district", "state"] = "district"
        elif total:
            if state_seen:
                raise MarketArrivalExtractionError("Duplicate published Rajasthan total row")
            state_seen = True
            row_number = 0
            district = "RAJ. STATE"
            values = total.group(1).split()
            row_type = "state"
        else:
            if re.match(r"^\s*\d+\.", line) or line.upper().startswith("RAJ. STATE"):
                raise MarketArrivalExtractionError(f"Malformed or misaligned market-arrival row: {line!r}")
            # Repeated headers and the page footer are expected non-data lines.
            continue
        if len(values) != len(COMMODITY_COLUMNS):
            raise MarketArrivalExtractionError(f"Row {district} has {len(values)} columns; expected {len(COMMODITY_COLUMNS)}")
        candidates.extend(
            _candidate(
                row_number=row_number,
                district=district,
                commodity=commodity,
                original=value,
                row_type=row_type,
                physical_page=physical_page,
                printed_page=printed_page,
                source_sha256=source_sha256,
            )
            for commodity, value in zip(COMMODITY_COLUMNS, values)
        )
    if len(row_numbers) != DISTRICT_COUNT or not state_seen:
        raise MarketArrivalExtractionError(
            f"Expected {DISTRICT_COUNT} district rows and one published total; found {len(row_numbers)} and {state_seen}"
        )
    return candidates


def compare_aggregate_totals(candidates: Sequence[MarketArrivalCandidate]) -> list[AggregateComparison]:
    district = [candidate for candidate in candidates if candidate.geographic_aggregation_level == "district"]
    state = [candidate for candidate in candidates if candidate.geographic_aggregation_level == "state"]
    results: list[AggregateComparison] = []
    for commodity in COMMODITY_COLUMNS:
        district_values = [candidate.parsed_decimal_value for candidate in district if candidate.original_commodity_label == commodity]
        total = next(candidate.parsed_decimal_value for candidate in state if candidate.original_commodity_label == commodity)
        if any(value is None for value in district_values) or total is None:
            continue
        district_sum = sum((value for value in district_values if value is not None), Decimal(0))
        difference = total - district_sum
        results.append(
            AggregateComparison(
                commodity_label=commodity,
                extracted_district_sum=district_sum,
                published_state_total=total,
                difference=difference,
                status="match" if difference == 0 else "discrepancy",
            )
        )
    return results


def extract_market_arrivals(path: str | Path) -> MarketArrivalExtractionResult:
    source_path = Path(path)
    if not source_path.is_file():
        raise MarketArrivalExtractionError(f"Source file does not exist: {source_path}")
    source_hash = sha256_file(source_path)
    if source_hash != EXPECTED_SHA256:
        raise MarketArrivalExtractionError(f"Source SHA-256 mismatch: expected {EXPECTED_SHA256}, got {source_hash}")
    reader = PdfReader(str(source_path))
    texts = [page.extract_text() or "" for page in reader.pages]
    selected_text = texts[PHYSICAL_PAGE - 1]
    candidates = parse_cereals_page(selected_text, source_sha256=source_hash)
    comparisons = compare_aggregate_totals(candidates)
    warnings = [
        f"published_total_discrepancy:{comparison.commodity_label}:{comparison.difference}"
        for comparison in comparisons
        if comparison.status == "discrepancy"
    ]
    return MarketArrivalExtractionResult(
        source_id=SOURCE_ID,
        source_path=str(source_path),
        source_sha256=source_hash,
        source_bytes=source_path.stat().st_size,
        pdf_page_count=len(reader.pages),
        extractable_page_count=sum(bool(text.strip()) for text in texts),
        reference_period=REFERENCE_PERIOD,
        table_identifier=TABLE_ID,
        table_title=TABLE_TITLE,
        section_title=SECTION_TITLE,
        selected_physical_pages=[PHYSICAL_PAGE],
        selected_printed_pages=[PRINTED_PAGE],
        unit=UNIT,
        candidates=candidates,
        aggregate_comparisons=comparisons,
        warnings=warnings,
        district_row_count=len({candidate.original_district_label for candidate in candidates if candidate.geographic_aggregation_level == "district"}),
        published_total_count=len({candidate.original_district_label for candidate in candidates if candidate.geographic_aggregation_level == "state"}),
        valid_numeric_count=sum(candidate.parsed_decimal_value is not None for candidate in candidates),
        unresolved_count=sum(candidate.parsed_decimal_value is None for candidate in candidates),
    )
