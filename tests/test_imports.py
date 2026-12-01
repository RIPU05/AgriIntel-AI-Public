"""Synthetic test fixtures only; these are not agricultural research records."""

import csv
import json

import pytest
from openpyxl import Workbook, load_workbook

from agriintel.imports import SOURCES, check_source_file, export_xlsx, import_fpos, mark_human_verified


SOURCE_ID = "sfac_rajasthan_old_programmes"
HEADERS = ["page_number", "row_number", "state", "district", "fpo_name", "registration_date"]


def synthetic_csv(tmp_path, rows):
    path = tmp_path / "SYNTHETIC-fixture.csv"
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=HEADERS)
        writer.writeheader()
        writer.writerows(rows)
    return path


def synthetic_row(**overrides):
    row = dict(page_number="7", row_number="99", state="Synthetic State", district="Example District", fpo_name="Synthetic Test FPO", registration_date="2.Jan.20")
    row.update(overrides)
    return row


def test_csv_preserves_provenance_raw_values_and_date(tmp_path):
    path = synthetic_csv(tmp_path, [synthetic_row()])
    records = import_fpos(path, source_id=SOURCE_ID, retrieved_on="2026-12-01")
    record = records[0]
    assert record.raw_values["registration_date"] == "2.Jan.20"
    assert record.registration_date == "2020-01-02"
    assert record.evidence_locator == "PDF page 7, S. No. 99; input row 2"
    assert record.source_url == SOURCES[SOURCE_ID].url
    assert record.source_sha256 == SOURCES[SOURCE_ID].source_sha256
    assert record.status == "extracted"
    assert record.verification_events == []


def test_missing_invalid_dates_and_duplicates_remain_reviewable(tmp_path):
    path = synthetic_csv(tmp_path, [
        synthetic_row(registration_date=""),
        synthetic_row(row_number="100", registration_date="bad date"),
        synthetic_row(row_number="101", district="Other District", fpo_name="Other Synthetic FPO", registration_date="0"),
    ])
    records = import_fpos(path, source_id=SOURCE_ID, retrieved_on="2026-12-01")
    assert [r.registration_date for r in records] == [None, None, None]
    assert all(r.status == "needs_review" for r in records)
    assert records[0].duplicate and records[1].duplicate
    assert records[0].raw_values["registration_date"] == ""
    assert records[2].raw_values["registration_date"] == "0"
    assert len(records) == 3  # Conflicting claims are retained.


def test_human_verification_needs_explicit_evidence_and_reviewer(tmp_path):
    record = import_fpos(synthetic_csv(tmp_path, [synthetic_row()]), source_id=SOURCE_ID, retrieved_on="2026-12-01")[0]
    with pytest.raises(ValueError):
        mark_human_verified(record, reviewer="", reason="checked", evidence_checked=True)
    with pytest.raises(ValueError):
        mark_human_verified(record, reviewer="Reviewer", reason="checked", evidence_checked=False)
    assert record.status == "extracted"
    mark_human_verified(record, reviewer="Synthetic Reviewer", reason="Synthetic evidence checked", evidence_checked=True)
    assert record.status == "human_verified"
    assert len(record.verification_events) == 1
    with pytest.raises(ValueError):
        mark_human_verified(record, reviewer="Reviewer", reason="again", evidence_checked=True)


def test_xlsx_input_and_export_preserve_null_and_provenance(tmp_path):
    input_path = tmp_path / "SYNTHETIC-fixture.xlsx"
    workbook = Workbook()
    sheet = workbook.active
    sheet.append(HEADERS)
    sheet.append(["7", "99", "Synthetic State", "Example District", "Synthetic Test FPO", None])
    workbook.save(input_path)
    record = import_fpos(input_path, source_id=SOURCE_ID, retrieved_on="2026-12-01")[0]
    assert record.registration_date is None
    assert record.status == "needs_review"
    output_path = tmp_path / "SYNTHETIC-export.xlsx"
    export_xlsx([record], output_path)
    output = load_workbook(output_path, read_only=True)
    try:
        rows = list(output["FPO evidence"].values)
        exported = dict(zip(rows[0], rows[1]))
        assert exported["registration_date"] is None
        assert exported["source_url"] == SOURCES[SOURCE_ID].url
        assert exported["source_publication_date"] is None
        assert exported["status"] == "needs_review"
        assert json.loads(exported["raw_values_json"])["registration_date"] is None
    finally:
        output.close()


def test_required_columns_and_locator(tmp_path):
    path = tmp_path / "SYNTHETIC-invalid.csv"
    path.write_text("district,fpo_name\nExample District,Synthetic Test FPO\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Required columns"):
        import_fpos(path, source_id=SOURCE_ID, retrieved_on="2026-12-01")
    path = synthetic_csv(tmp_path, [synthetic_row(page_number="")])
    with pytest.raises(ValueError, match="Missing source page"):
        import_fpos(path, source_id=SOURCE_ID, retrieved_on="2026-12-01")


def test_source_hash_rejects_unrelated_file(tmp_path):
    path = tmp_path / "SYNTHETIC-not-an-official-source.pdf"
    path.write_bytes(b"synthetic fixture, not a real PDF")
    with pytest.raises(ValueError, match="SHA-256"):
        check_source_file(path, source_id=SOURCE_ID)


def test_workbook_readable_research_view_preserves_evidence(tmp_path):
    path = synthetic_csv(tmp_path, [synthetic_row(registration_date="12.Okt.19")])
    record = import_fpos(path, source_id=SOURCE_ID, retrieved_on="2026-12-01")[0]
    output_path = tmp_path / "SYNTHETIC-readable.xlsx"
    export_xlsx([record], output_path)
    workbook = load_workbook(output_path)
    try:
        assert workbook.sheetnames == ["Research records", "FPO evidence", "Data quality", "Methodology"]
        view = workbook["Research records"]
        assert view.freeze_panes == "A2"
        assert view.auto_filter.ref == "A1:H2"
        assert view.column_dimensions["D"].width >= 35
        headers = [cell.value for cell in view[1]]
        row = dict(zip(headers, [cell.value for cell in view[2]]))
        assert row["Registration date as printed"] == "12.Okt.19"
        assert row["Registration date ISO"] is None
        assert row["Review status"] == "needs_review"
        evidence = workbook["FPO evidence"]
        assert evidence.freeze_panes == "A2"
        assert evidence.auto_filter.ref == "A1:S2"
        raw = json.loads(evidence["L2"].value)
        assert raw["registration_date"] == "12.Okt.19"
        assert evidence["J2"].value == SOURCES[SOURCE_ID].source_sha256
        assert workbook["Data quality"].freeze_panes == "A2"
    finally:
        workbook.close()
