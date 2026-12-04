from decimal import Decimal

import pytest
from openpyxl import load_workbook

from backend.agriintel.crop_candidate_export import export_crop_workbook
from backend.agriintel.crop_extract import CropExtractionError, CropExtractionResult, parse_kharif_cereal_page


def _page(*rows: str, state: str = "RAJ. STATE 10 20 30 40 50 150") -> str:
    return "\n".join([
        "TABLE : 8", "(IN M.T.)", "CROPWISE PRODUCTION (2022-23)", "KHARIF CEREAL",
        "DISTRICT RICE JOWAR BAJRA MAIZE SMALL MILLETS TOTAL", *rows, state, "57",
    ])


def _rows() -> list[str]:
    return [f"{index} District {index} 1 2 3 4 5 15" for index in range(1, 34)]


def test_parser_preserves_provenance_and_zero() -> None:
    candidates = parse_kharif_cereal_page(_page(*_rows()[:-1], "33 District 33 0 3 4 5 0 12"))
    rice = next(candidate for candidate in candidates if candidate.original_district_name == "District 33" and candidate.original_crop_name == "RICE")
    assert rice.parsed_numeric_value == Decimal("0")
    assert rice.row_locator.startswith("physical PDF page 105")
    assert rice.row_type == "district"
    assert len(candidates) == 204


def test_dash_is_unresolved_not_zero() -> None:
    rows = _rows()
    rows[0] = "1 District 1 - 2 3 4 5 14"
    candidates = parse_kharif_cereal_page(_page(*rows))
    rice = next(candidate for candidate in candidates if candidate.original_district_name == "District 1" and candidate.original_crop_name == "RICE")
    assert rice.parsed_numeric_value is None
    assert "missing_or_unresolved_numeric_value" in rice.extraction_warnings


def test_requires_expected_shape() -> None:
    with pytest.raises(CropExtractionError, match="expected Table 8"):
        parse_kharif_cereal_page("not a source page")


def test_rejects_duplicate_district_row() -> None:
    rows = _rows()
    rows[1] = rows[0]
    with pytest.raises(CropExtractionError, match="Duplicate district"):
        parse_kharif_cereal_page(_page(*rows))


def test_rejects_incomplete_district_set() -> None:
    with pytest.raises(CropExtractionError, match="Expected 33 district"):
        parse_kharif_cereal_page(_page(*_rows()[:-1]))


def test_workbook_export_is_formula_safe(tmp_path) -> None:
    candidates = parse_kharif_cereal_page(_page(*_rows()))
    result = CropExtractionResult(
        source_id="synthetic", source_path="synthetic.pdf", source_sha256="synthetic", source_bytes=1,
        pdf_page_count=1, extractable_page_count=1, reference_period="2022-23", selected_physical_page=105,
        selected_printed_page=57, table_identifier="synthetic", table_title="Synthetic", unit="M.T.",
        candidates=candidates, aggregate_comparisons=[], warnings=[], district_row_count=33,
        state_total_count=1, valid_numeric_count=204, unresolved_count=0,
    )
    path = export_crop_workbook(result, tmp_path / "review.xlsx")
    workbook = load_workbook(path, data_only=False)
    assert set(workbook.sheetnames) == {"Extraction Summary", "Crop Production Candidates", "Aggregate Comparisons", "Data Quality Issues", "Source Provenance", "Review Checklist"}
    assert all(cell.data_type != "f" for sheet in workbook.worksheets for row in sheet.iter_rows() for cell in row)
