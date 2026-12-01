"""Narrow importer for manually transcribed SFAC FPO rows."""

from __future__ import annotations

import csv
import hashlib
import json
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
from typing import Literal

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill


Status = Literal["extracted", "needs_review", "human_verified"]
REQUIRED_COLUMNS = ("page_number", "row_number", "state", "district", "fpo_name", "registration_date")


@dataclass(frozen=True)
class Source:
    id: str
    publisher: str
    title: str
    url: str
    publication_date: str | None
    reference_period_note: str
    access_method: str
    source_sha256: str


SOURCES = {
    "sfac_rajasthan_old_programmes": Source(
        id="sfac_rajasthan_old_programmes",
        publisher="Small Farmers' Agri-Business Consortium",
        title="List of FPOs Promoted by SFAC in the State of Rajasthan",
        url="https://sfacindia.com/PDFs/List-of-FPO%20identified-by-SFAC/List%20of%20FPOs%20in%20the%20State%20of%20Rajasthan.pdf?var=9958569.25855",
        publication_date=None,
        reference_period_note="Registration date is row-specific; PDF list-as-of date unknown",
        access_method="Public PDF; selected rows extracted into local review CSV",
        source_sha256="a8bf54704ee1105a19d2c9b1e930b772b8af99c11681866a83ea929dcfea4e48",
    )
}


@dataclass
class Record:
    source_id: str
    source_url: str
    publisher: str
    source_title: str
    source_publication_date: str | None
    source_reference_period_note: str
    retrieved_on: str
    input_file: str
    input_sha256: str
    source_sha256: str
    evidence_locator: str
    raw_values: dict[str, str | None]
    district: str | None
    fpo_name: str | None
    registration_date: str | None
    status: Status = "extracted"
    duplicate: bool = False
    review_notes: list[str] = field(default_factory=list)
    verification_events: list[dict[str, str]] = field(default_factory=list)


def _normalized_text(value: str | None) -> str | None:
    return value.strip() or None if value is not None else None


def _registration_date(value: str | None) -> str | None:
    if not value:
        return None
    for pattern in ("%d.%b.%y", "%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(value.strip(), pattern).date().isoformat()
        except ValueError:
            pass
    return None


def _rows(path: Path) -> list[dict[str, str | None]]:
    if path.suffix.lower() == ".csv":
        with path.open(newline="", encoding="utf-8-sig") as stream:
            reader = csv.DictReader(stream)
            if reader.fieldnames is None or not set(REQUIRED_COLUMNS) <= set(reader.fieldnames):
                raise ValueError(f"Required columns: {', '.join(REQUIRED_COLUMNS)}")
            return [{key: value for key, value in row.items()} for row in reader]
    if path.suffix.lower() == ".xlsx":
        workbook = load_workbook(path, read_only=True, data_only=True)
        try:
            sheet = workbook.active
            values = sheet.iter_rows(values_only=True)
            headers = [str(value) if value is not None else "" for value in next(values)]
            if not set(REQUIRED_COLUMNS) <= set(headers):
                raise ValueError(f"Required columns: {', '.join(REQUIRED_COLUMNS)}")
            return [dict(zip(headers, (None if cell is None else cell.date().isoformat() if isinstance(cell, datetime) else cell.isoformat() if isinstance(cell, date) else str(cell) for cell in row))) for row in values]
        finally:
            workbook.close()
    raise ValueError("Input must be CSV or XLSX")


def check_source_file(path: str | Path, *, source_id: str) -> None:
    digest = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    if digest != SOURCES[source_id].source_sha256:
        raise ValueError("Source file SHA-256 does not match the registry")


def import_fpos(path: str | Path, *, source_id: str, retrieved_on: str) -> list[Record]:
    source = SOURCES[source_id]
    path = Path(path)
    date.fromisoformat(retrieved_on)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    records: list[Record] = []
    seen: dict[tuple[str, str], Record] = {}
    for index, raw in enumerate(_rows(path), start=2):
        row_number = _normalized_text(raw.get("row_number"))
        page_number = _normalized_text(raw.get("page_number"))
        if not row_number or not page_number:
            raise ValueError(f"Missing source page or row number at input row {index}")
        district = _normalized_text(raw.get("district"))
        name = _normalized_text(raw.get("fpo_name"))
        raw_date = _normalized_text(raw.get("registration_date"))
        normalized_date = _registration_date(raw_date)
        record = Record(
            source_id=source.id,
            source_url=source.url,
            publisher=source.publisher,
            source_title=source.title,
            source_publication_date=source.publication_date,
            source_reference_period_note=source.reference_period_note,
            retrieved_on=retrieved_on,
            input_file=path.name,
            input_sha256=digest,
            source_sha256=source.source_sha256,
            evidence_locator=f"PDF page {page_number}, S. No. {row_number}; input row {index}",
            raw_values=raw,
            district=district,
            fpo_name=name,
            registration_date=normalized_date,
        )
        if not district or not name:
            record.review_notes.append("Missing district or FPO name")
        if raw_date and not normalized_date:
            record.review_notes.append("Unparsed registration date")
        if not raw_date:
            record.review_notes.append("Registration date not reported in input")
        if _normalized_text(raw.get("extraction_notes")):
            record.review_notes.append(f"PDF extraction: {raw['extraction_notes']}")
        if district and name:
            key = (district.casefold(), name.casefold())
            if key in seen:
                record.duplicate = seen[key].duplicate = True
                record.review_notes.append("Possible duplicate; preserve both claims")
                seen[key].review_notes.append("Possible duplicate; preserve both claims")
                seen[key].status = "needs_review"
            else:
                seen[key] = record
        if record.review_notes:
            record.status = "needs_review"
        records.append(record)
    return records


def mark_human_verified(record: Record, *, reviewer: str, reason: str, evidence_checked: bool) -> None:
    if record.status != "extracted" or record.duplicate or not evidence_checked or not reviewer.strip() or not reason.strip():
        raise ValueError("Human verification requires an extracted unique record, checked evidence, reviewer and reason")
    record.verification_events.append({"reviewer": reviewer, "reason": reason, "date": date.today().isoformat()})
    record.status = "human_verified"


def export_xlsx(records: list[Record], path: str | Path) -> None:
    workbook = Workbook()
    view = workbook.active
    view.title = "Research records"
    view.append(("PDF page", "S. No.", "District", "FPO name", "Registration date as printed",
                 "Registration date ISO", "Review status", "Review notes"))
    for record in records:
        view.append((record.raw_values.get("page_number"), record.raw_values.get("row_number"),
                     record.district, record.fpo_name, record.raw_values.get("registration_date"),
                     record.registration_date, record.status, "; ".join(record.review_notes)))
    sheet = workbook.create_sheet("FPO evidence")
    columns = (
        "source_id", "publisher", "source_title", "source_url", "source_publication_date",
        "source_reference_period_note", "retrieved_on", "input_file", "input_sha256",
        "source_sha256", "evidence_locator", "raw_values_json", "district", "fpo_name", "registration_date",
        "status", "duplicate", "review_notes", "verification_events_json",
    )
    sheet.append(columns)
    for record in records:
        sheet.append((
            record.source_id, record.publisher, record.source_title, record.source_url,
            record.source_publication_date, record.source_reference_period_note,
            record.retrieved_on, record.input_file, record.input_sha256, record.source_sha256,
            record.evidence_locator, json.dumps(record.raw_values, ensure_ascii=False),
            record.district, record.fpo_name, record.registration_date, record.status,
            record.duplicate, "; ".join(record.review_notes),
            json.dumps(record.verification_events, ensure_ascii=False),
        ))
    summary = workbook.create_sheet("Data quality")
    summary.append(("Metric", "Value"))
    summary.append(("Total records", len(records)))
    summary.append(("Records requiring review", sum(record.status == "needs_review" for record in records)))
    summary.append(("Duplicate candidates", sum(record.duplicate for record in records)))
    for field_name in ("district", "fpo_name", "registration_date"):
        summary.append((f"Missing normalized {field_name}", sum(getattr(record, field_name) is None for record in records)))
    summary.append(("Source publication / list-as-of date", "Not reported in inspected PDF"))
    summary.append(("Current operational status", "Not established by historical listing"))
    method = workbook.create_sheet("Methodology")
    method.append(("Research method and limitations",))
    for line in (
        "Source: SFAC, List of FPOs Promoted by SFAC in the State of Rajasthan.",
        "Original PDF SHA-256 and URL are retained in each record.",
        "pypdf segmented numbered rows; Codex audited selected fields against extracted PDF text. Human review remains pending.",
        "Raw values and normalized values are separate; ambiguous dates remain unparsed and require review.",
        "The date strings 12.Okt.19 and 31.Okt.19 remain raw with no normalized date in this sample.",
        "Extracted and needs_review do not mean human_verified; no current status is established.",
        "Local review CSV can be manually corrected before reimport and export.",
    ):
        method.append((line,))
    _style_sheet(view, {"A": 12, "B": 12, "C": 20, "D": 55, "E": 27, "F": 24, "G": 20, "H": 46}, filter_rows=True)
    _style_sheet(sheet, {"A": 30, "B": 38, "C": 53, "D": 65, "E": 24, "F": 55,
                         "G": 17, "H": 29, "I": 66, "J": 66, "K": 42, "L": 70,
                         "M": 20, "N": 55, "O": 24, "P": 19, "Q": 15, "R": 42, "S": 45}, filter_rows=True)
    _style_sheet(summary, {"A": 40, "B": 63})
    _style_sheet(method, {"A": 105})
    for row in view.iter_rows(min_row=2):
        if row[6].value == "needs_review":
            row[6].fill = PatternFill("solid", fgColor="FFF0C2")
            row[6].font = Font(color="7A4D00", bold=True)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(path)


def _style_sheet(sheet, widths: dict[str, int], *, filter_rows: bool = False) -> None:
    sheet.freeze_panes = "A2"
    sheet.sheet_view.zoomScale = 85
    sheet.row_dimensions[1].height = 31
    sheet.sheet_properties.pageSetUpPr.fitToPage = True
    if filter_rows:
        sheet.auto_filter.ref = sheet.dimensions
    for letter, width in widths.items():
        sheet.column_dimensions[letter].width = width
    for cell in sheet[1]:
        cell.fill = PatternFill("solid", fgColor="173A52")
        cell.font = Font(color="FFFFFF", bold=True)
        cell.alignment = Alignment(vertical="center", wrap_text=True)
    for row in sheet.iter_rows(min_row=2):
        sheet.row_dimensions[row[0].row].height = 34 if sheet.title != "Methodology" else 45
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            if cell.row % 2 == 0:
                cell.fill = PatternFill("solid", fgColor="F2F6F8")
