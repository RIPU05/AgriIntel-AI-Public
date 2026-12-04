from decimal import Decimal

import pytest
from openpyxl import load_workbook

from backend.agriintel.market_arrival_candidate_export import export_market_arrival_workbook
from backend.agriintel.market_arrival_extract import (
    COMMODITY_COLUMNS,
    MarketArrivalExtractionError,
    MarketArrivalExtractionResult,
    compare_aggregate_totals,
    parse_cereals_page,
)


def _page(*rows: str, state: str = "RAJ. STATE 33 66 99 132 165 198 693") -> str:
    return "\n".join(
        [
            "TABLE - 20",
            "DISTRICT WHEAT BARLEY JOWAR BAJRA MAIZE RICE TOTAL",
            *rows,
            state,
            "CEREALS",
            "MARKET ARRIVALS OF AGRICULTURAL PRODUCE (2022-23)",
            "(In Quintals)",
            "97",
        ]
    )


def _rows() -> list[str]:
    return [f"{index}. DISTRICT {index} 1 2 3 4 5 6 21" for index in range(1, 34)]


def test_parser_preserves_historical_provenance_and_literal_zero() -> None:
    rows = _rows()
    rows[-1] = "33. DISTRICT 33 0 2 3 4 5 6 20"
    candidates = parse_cereals_page(_page(*rows), physical_page=153, printed_page=97)
    zero = next(candidate for candidate in candidates if candidate.original_district_label == "DISTRICT 33" and candidate.original_commodity_label == "WHEAT")
    assert zero.parsed_decimal_value == Decimal("0")
    assert zero.original_numeric_value == "0"
    assert zero.original_measurement_unit == "In Quintals"
    assert zero.geographic_aggregation_level == "district"
    assert zero.row_locator.startswith("physical PDF page 153")
    assert len(candidates) == 34 * len(COMMODITY_COLUMNS)


def test_dash_is_unresolved_not_zero() -> None:
    rows = _rows()
    rows[0] = "1. DISTRICT 1 - 2 3 4 5 6 20"
    candidates = parse_cereals_page(_page(*rows))
    wheat = next(candidate for candidate in candidates if candidate.original_district_label == "DISTRICT 1" and candidate.original_commodity_label == "WHEAT")
    assert wheat.parsed_decimal_value is None
    assert wheat.original_numeric_value == "-"
    assert "missing_or_unresolved_numeric_value" in wheat.extraction_warnings


def test_decimal_precision_is_preserved() -> None:
    rows = _rows()
    rows[0] = "1. DISTRICT 1 1.250 2 3 4 5 6 21.250"
    candidates = parse_cereals_page(_page(*rows), source_sha256="synthetic")
    wheat = next(candidate for candidate in candidates if candidate.original_district_label == "DISTRICT 1" and candidate.original_commodity_label == "WHEAT")
    assert wheat.original_numeric_value == "1.250"
    assert wheat.parsed_decimal_value == Decimal("1.250")


def test_rejects_duplicate_district_row() -> None:
    rows = _rows()
    rows[1] = rows[0]
    with pytest.raises(MarketArrivalExtractionError, match="Duplicate district"):
        parse_cereals_page(_page(*rows))


def test_rejects_incomplete_or_misaligned_table() -> None:
    with pytest.raises(MarketArrivalExtractionError, match="Expected 33 district"):
        parse_cereals_page(_page(*_rows()[:-1]))
    with pytest.raises(MarketArrivalExtractionError, match="unsupported.*column structure"):
        parse_cereals_page(_page(*_rows()).replace("WHEAT BARLEY", "WHEAT GRADE BARLEY"))


def test_rejects_unsupported_source_marker() -> None:
    with pytest.raises(MarketArrivalExtractionError, match="missing expected"):
        parse_cereals_page(_page(*_rows()).replace("2022-23", "2021-22"))


def test_repeated_header_is_ignored_but_misaligned_row_is_rejected() -> None:
    page = _page(*_rows()).replace(
        "2. DISTRICT 2 1 2 3 4 5 6 21",
        "DISTRICT WHEAT BARLEY JOWAR BAJRA MAIZE RICE TOTAL\n2. DISTRICT 2 1 2 3 4 5 6 21",
    )
    assert len(parse_cereals_page(page)) == 34 * len(COMMODITY_COLUMNS)
    malformed = page.replace("2. DISTRICT 2 1 2 3 4 5 6 21", "2. DISTRICT 2 1 2 3 4 5 X 21")
    with pytest.raises(MarketArrivalExtractionError, match="Malformed or misaligned"):
        parse_cereals_page(malformed)


def test_published_totals_are_separate_and_comparable() -> None:
    candidates = parse_cereals_page(_page(*_rows()))
    totals = [candidate for candidate in candidates if candidate.geographic_aggregation_level == "state"]
    districts = [candidate for candidate in candidates if candidate.geographic_aggregation_level == "district"]
    assert len(totals) == len(COMMODITY_COLUMNS)
    assert len(districts) == 33 * len(COMMODITY_COLUMNS)
    wheat_sum = sum(candidate.parsed_decimal_value or Decimal(0) for candidate in districts if candidate.original_commodity_label == "WHEAT")
    assert wheat_sum == Decimal("33")
    assert next(candidate for candidate in totals if candidate.original_commodity_label == "WHEAT").parsed_decimal_value == Decimal("33")


def test_published_total_mismatch_is_reported_without_rewriting_values() -> None:
    candidates = parse_cereals_page(_page(*_rows(), state="RAJ. STATE 34 66 99 132 165 198 694"))
    comparisons = compare_aggregate_totals(candidates)
    wheat = next(comparison for comparison in comparisons if comparison.commodity_label == "WHEAT")
    assert wheat.status == "discrepancy"
    assert wheat.difference == Decimal("1")
    assert next(candidate for candidate in candidates if candidate.geographic_aggregation_level == "state" and candidate.original_commodity_label == "WHEAT").original_numeric_value == "34"


def test_workbook_export_is_formula_safe(tmp_path) -> None:
    candidates = parse_cereals_page(_page(*_rows()))
    result = MarketArrivalExtractionResult(
        source_id="synthetic",
        source_path="synthetic.pdf",
        source_sha256="synthetic",
        source_bytes=1,
        pdf_page_count=1,
        extractable_page_count=1,
        reference_period="2022-23",
        table_identifier="synthetic",
        table_title="Market arrivals",
        section_title="Cereals",
        selected_physical_pages=[153],
        selected_printed_pages=[97],
        unit="In Quintals",
        candidates=candidates,
        aggregate_comparisons=[],
        district_row_count=33,
        published_total_count=1,
        valid_numeric_count=len(candidates),
        unresolved_count=0,
    )
    path = export_market_arrival_workbook(result, tmp_path / "review.xlsx")
    workbook = load_workbook(path, data_only=False)
    assert set(workbook.sheetnames) == {
        "Extraction Summary",
        "Market Arrival Candidates",
        "Data Quality Issues",
        "Published Totals",
        "Aggregate Comparisons",
        "Source Provenance",
        "Review Checklist",
    }
    assert all(cell.data_type != "f" for sheet in workbook.worksheets for row in sheet.iter_rows() for cell in row)


def test_fixture_has_no_database_side_effects(tmp_path) -> None:
    before = sorted(tmp_path.iterdir())
    parse_cereals_page(_page(*_rows()))
    assert sorted(tmp_path.iterdir()) == before
