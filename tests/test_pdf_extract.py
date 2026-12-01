"""Synthetic PDF text fixtures; no invented agricultural research records."""

from openpyxl import load_workbook

from agriintel.imports import import_fpos, export_xlsx
from agriintel.pdf_extract import extract_page, flag_row_sequence, write_review_csv


def test_wrapped_name_row_and_provenance(tmp_path):
    text = ("4 Rajasthan Example District Vegetable Initiative\nSynthetic Institution (TEST)\n"
            "Synthetic Wrapped\nProducer Company Ltd.\nProducer Company U123\n2.Jan.20 Address\n"
            "5 Rajasthan Example District Vegetable Initiative\nSynthetic Institution (TEST)\n"
            "Second Synthetic Company Ltd.\nProducer Company U456\n3.Jan.20 Address\n")
    candidates = extract_page(text, 3)
    assert len(candidates) == 2
    assert candidates[0].fpo_name == "Synthetic Wrapped Producer Company Ltd."
    assert candidates[0].district == "Example District"
    assert candidates[0].registration_date == "2.Jan.20"
    assert "5 Rajasthan" not in candidates[0].raw_row_text
    path = tmp_path / "review.csv"
    write_review_csv(candidates, path)
    records = import_fpos(path, source_id="sfac_rajasthan_old_programmes", retrieved_on="2026-12-01")
    assert records[0].evidence_locator == "PDF page 3, S. No. 4; input row 2"
    assert records[0].raw_values["source_excerpt"].startswith("4 Rajasthan")
    assert "Address" not in records[0].raw_values["source_excerpt"]


def test_damaged_and_missing_fields_require_review(tmp_path):
    text = ("7 Rajasthan Example District NFSM-Test\nSynthetic Institution (TEST)\n"
            "Synthetic Damaged Ltd.\nProducer Company U123\n17.J�n.20 Address\n"
            "8 Rajasthan Example District NFSM-Test\nMissing fields\n")
    candidates = extract_page(text, 2)
    assert candidates[0].registration_date == "17.J�n.20"
    assert candidates[0].issues == ("Registration date glyph damaged",)
    assert len(candidates[1].issues) == 2
    path = tmp_path / "review.csv"
    write_review_csv(candidates, path)
    records = import_fpos(path, source_id="sfac_rajasthan_old_programmes", retrieved_on="2026-12-01")
    assert all(record.status == "needs_review" for record in records)
    assert records[0].registration_date is None
    assert records[1].fpo_name is None


def test_quality_export_counts_duplicate_and_missing(tmp_path):
    text = ("7 Rajasthan Example District NFSM-Test\nSynthetic Institution (TEST)\n"
            "Synthetic Name Ltd.\nProducer Company U123\n2.Jan.20 Address\n"
            "8 Rajasthan Example District NFSM-Test\nSynthetic Institution (TEST)\n"
            "Synthetic Name Ltd.\nProducer Company U456\n3.Jan.20 Address\n")
    path = tmp_path / "review.csv"
    write_review_csv(extract_page(text, 2), path)
    records = import_fpos(path, source_id="sfac_rajasthan_old_programmes", retrieved_on="2026-12-01")
    output = tmp_path / "output.xlsx"
    export_xlsx(records, output)
    workbook = load_workbook(output, read_only=True)
    try:
        quality = dict(workbook["Data quality"].values)
        assert quality["Total records"] == 2
        assert quality["Records requiring review"] == 2
        assert quality["Duplicate candidates"] == 2
        assert quality["Missing normalized registration_date"] == 0
        assert len(list(workbook["FPO evidence"].values)) == 3
        assert "Methodology" in workbook.sheetnames
    finally:
        workbook.close()


def test_missing_pdf_row_number_is_flagged():
    text = ("1 Rajasthan Example District NFSM-Test\nSynthetic Institution (TEST)\n"
            "First Synthetic Ltd.\nProducer Company U123\n2.Jan.20 Address\n"
            "3 Rajasthan Example District NFSM-Test\nSynthetic Institution (TEST)\n"
            "Third Synthetic Ltd.\nProducer Company U456\n3.Jan.20 Address\n")
    candidates = flag_row_sequence(extract_page(text, 1))
    assert candidates[0].issues == ()
    assert candidates[1].issues == ("Row sequence uncertain after S. No. 1",)
