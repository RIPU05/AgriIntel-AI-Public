from decimal import Decimal

import pytest
from openpyxl import load_workbook
from pypdf import PdfWriter

from agriintel.infrastructure.cold_chain_projects import parse_cold_chain_projects_fixture
from agriintel.infrastructure.cold_storage_statistics import parse_cold_storage_statistics_fixture
from agriintel.infrastructure.contracts import InfrastructureExtractionError, verify_pdf_artifact
from agriintel.infrastructure.warehouse_directory import parse_warehouse_directory_fixture
from agriintel.infrastructure.workbook import export_infrastructure_review_workbook


WAREHOUSE_FIXTURE = """S. No.|District|Location of Warehouse|Name Incharge|Post|Mobile No.|Mail ID
S. No.|District|Location of Warehouse|Name Incharge|Post|Mobile No.|Mail ID
1|FICTIONAL JAIPUR|Alpha Warehouse|Fictional Person|Manager|[PHONE REMOVED]|person@example.invalid
2||Beta Warehouse|Another Fictional Person|Manager|[PHONE REMOVED]|another@example.invalid
3|FICTIONAL KOTA|Gamma Warehouse|Third Fictional Person|Keeper|[PHONE REMOVED]|third@example.invalid
3|FICTIONAL KOTA|Gamma Warehouse Duplicate|Third Fictional Person|Keeper|[PHONE REMOVED]|third@example.invalid
"""

COLD_STORAGE_FIXTURE = """measure|category|value|unit|category_level|reference_period|district
facility_count|operating cold stores|0|facilities|state|2013-14|
storage_capacity|usable cold-storage capacity|123456.750|metric_tonne|state|2013-14|
capacity_utilization|capacity utilization|78|percent|state|2013-14|
temperature_category|Chill (0 to 10 C)|57|percent|state|2013-14|
product_category|Horticulture / Agriculture|95|percent|state|2013-14|
storage_capacity|unreported capacity|-|metric_tonne|state|2013-14|
"""

PROJECT_FIXTURE = """row_number|project_name|project_id|district|state|category|project_cost|revised_grant|status
1|Fictional Cold Chain Jaipur|||Rajasthan|Integrated cold chain|12.50|3.25|Completed
2|Fictional Packhouse Kota|P-002|Kota|Rajasthan|Packhouse|8.75|2.00|Under Implementation
3|Fictional Unknown Project|||Rajasthan|Cold chain|1.00|-|Unknown status
"""


def test_warehouse_parser_continuations_and_privacy_minimization():
    result = parse_warehouse_directory_fixture(WAREHOUSE_FIXTURE)
    assert result.source_row_count == 4
    assert result.repeated_header_count == 2
    assert result.candidates[1].original_district_label == "FICTIONAL JAIPUR"
    assert result.candidates[0].review_status == "extracted"
    assert "duplicate_source_row_number" in result.candidates[-1].quality_issues
    assert "9999999999" not in result.model_dump_json()
    assert "example.invalid" not in result.model_dump_json()


def test_cold_storage_statistics_preserve_units_zero_and_missing():
    result = parse_cold_storage_statistics_fixture(COLD_STORAGE_FIXTURE)
    assert len(result.candidates) == 6
    assert result.candidates[0].parsed_decimal_value == Decimal("0")
    assert result.candidates[1].parsed_decimal_value == Decimal("123456.750")
    assert result.candidates[-1].parsed_decimal_value is None
    assert result.candidates[-1].original_numeric_value == "-"
    assert result.candidates[1].normalized_measurement_unit == "metric_tonne"
    assert all(item.statistical_measure != "storage_capacity" or item.original_measurement_unit == "metric_tonne" for item in result.candidates)


def test_project_parser_separates_status_and_financial_values():
    result = parse_cold_chain_projects_fixture(PROJECT_FIXTURE)
    assert len(result.candidates) == 3
    assert result.candidates[0].parsed_project_cost == Decimal("12.50")
    assert result.candidates[0].normalized_project_status == "completed"
    assert result.candidates[1].normalized_project_status == "under_implementation"
    assert result.candidates[2].normalized_project_status == "unknown"
    assert result.candidates[2].parsed_revised_grant is None
    assert "unresolved_project_status" in result.candidates[2].quality_issues


def test_unexpected_statistical_layout_is_rejected():
    with pytest.raises(InfrastructureExtractionError, match="missing the audited measure columns"):
        parse_cold_storage_statistics_fixture("measure|category\nfacility_count|stores\n")


def test_source_fingerprint_and_page_gate_rejects_unexpected_artifact(tmp_path):
    path = tmp_path / "fixture.pdf"
    writer = PdfWriter()
    writer.add_blank_page(width=100, height=100)
    with path.open("wb") as stream:
        writer.write(stream)
    with pytest.raises(InfrastructureExtractionError, match="SHA-256 mismatch"):
        verify_pdf_artifact(path, source_id="fixture", expected_sha256="0" * 64, expected_pages=1)


def test_workbook_is_formula_safe_and_contains_no_contact_columns(tmp_path):
    warehouse = parse_warehouse_directory_fixture(WAREHOUSE_FIXTURE)
    cold_storage = parse_cold_storage_statistics_fixture(COLD_STORAGE_FIXTURE)
    projects = parse_cold_chain_projects_fixture(PROJECT_FIXTURE)
    output = export_infrastructure_review_workbook(warehouse=warehouse, cold_storage=cold_storage, projects=projects, output_path=tmp_path / "SYNTHETIC-infrastructure-candidates.xlsx")
    workbook = load_workbook(output, data_only=False)
    assert workbook.sheetnames == ["Extraction Summary", "Warehouse Directory Candidates", "Cold Storage Statistics", "Cold Chain Project Candidates", "Data Quality Issues", "Source Provenance", "Review Checklist"]
    warehouse_headers = [cell.value for cell in workbook["Warehouse Directory Candidates"][1]]
    assert "Mobile No." not in warehouse_headers and "Mail ID" not in warehouse_headers
    assert all(not str(cell.value).startswith("=") for sheet in workbook.worksheets for row in sheet.iter_rows() for cell in row if cell.value is not None)
