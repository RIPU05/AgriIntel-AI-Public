"""Read-only historical research summaries and spreadsheet-safe local exports."""

import csv
import io
import math
import re
from collections import Counter
from datetime import date, datetime, timezone

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from sqlalchemy import select

from . import models, repository

MAX_EXPORT_ROWS = 5000
CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
FOREST = "103D2B"
SAGE = "DCE5D5"

RECORD_COLUMNS = ["Record ID", "Original FPO name", "Normalized FPO name", "District",
    "Original registration date", "Normalized registration date", "Review status",
    "Possible duplicate/conflict", "Source ID", "Publisher", "Original source URL",
    "PDF page", "Source row", "Source retrieval date", "Source reference period",
    "Source PDF SHA-256"]


def safe_cell(value):
    """Presentation-only escaping; never change stored research values."""
    if value is None:
        return ""
    if isinstance(value, (bool, int)):
        return "Yes" if value is True else "No" if value is False else value
    if hasattr(value, "isoformat") and not isinstance(value, str):
        return value.isoformat()
    cleaned = CONTROL.sub("", str(value))
    risky = cleaned.lstrip().startswith(("=", "+", "-", "@")) or cleaned.lower().startswith(("http://", "https://", "file://"))
    return "'" + cleaned if risky else cleaned


def xlsx_cell(value):
    return value if isinstance(value, (date, datetime)) else safe_cell(value)


def snapshot(session, *, district=None, review_status=None, search=None):
    query = repository.record_query(district=district, review_status=review_status, search=search)
    records = session.scalars(query.limit(MAX_EXPORT_ROWS + 1)).all()
    if len(records) > MAX_EXPORT_ROWS:
        raise OverflowError("Filtered result exceeds the local export limit")
    source_ids = {record.source_id for record in records}
    sources = session.scalars(select(models.Source).where(models.Source.id.in_(source_ids)).order_by(models.Source.id)).all() if source_ids else []
    runs = session.scalars(select(models.ImportRun).where(models.ImportRun.source_id.in_(source_ids)).order_by(models.ImportRun.id)).all() if source_ids else []
    ids = [record.id for record in records]
    event = models.VerificationEvent
    events = session.execute(select(event.id, event.record_id, event.reviewer, event.review_decision,
        event.reason, event.previous_status, event.new_status, event.timestamp).where(
        event.record_id.in_(ids)).order_by(event.id)).mappings().all() if ids else []
    return records, sources, runs, events


def summary(records, sources, runs):
    return {"record_rows": len(records),
        "district_counts": dict(sorted(Counter(record.district or "Not reported" for record in records).items())),
        "source_counts": dict(sorted(Counter(record.source_id for record in records).items())),
        "review_status_counts": dict(sorted(Counter(record.review_status for record in records).items())),
        "unresolved_registration_dates": sum(bool(record.raw_registration_date and not record.normalized_registration_date) for record in records),
        "possible_duplicate_rows": sum(bool(record.duplicate_flag) for record in records),
        "related_import_runs": len(runs),
        "domain": "Selected historical FPO source rows",
        "limitations": ["Research rows are not confirmed unique organizations",
            "Historical listings do not establish current operation",
            "Extracted does not mean human verified",
            "Original PDF and stored source excerpts are excluded from exports"]}


def record_rows(records, sources):
    by_id = {source.id: source for source in sources}
    for record in records:
        source = by_id[record.source_id]
        yield [record.id, record.raw_fpo_name, record.normalized_fpo_name, record.district,
            record.raw_registration_date, record.normalized_registration_date,
            record.review_status, record.duplicate_flag, record.source_id, source.publisher,
            source.original_url, record.evidence_page, record.evidence_row,
            source.retrieval_date, source.reference_period_notes, source.source_sha256]


def render_csv(records, sources):
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(RECORD_COLUMNS)
    for row in record_rows(records, sources):
        writer.writerow([safe_cell(value) for value in row])
    return ("\ufeff" + output.getvalue()).encode("utf-8")


def render_xlsx(records, sources, runs, events, *, filters):
    workbook = Workbook()
    workbook.remove(workbook.active)
    captured = datetime.now(timezone.utc).isoformat()
    overview = summary(records, sources, runs)
    sheets = {
        "Research Summary": [["Field", "Value"], ["Exported at (UTC)", captured],
            ["Dataset", overview["domain"]], ["Exported research rows", len(records)],
            ["Potential duplicate/conflict rows", overview["possible_duplicate_rows"]],
            ["Confirmed unique organizations", "Not established"],
            ["Unresolved registration dates", overview["unresolved_registration_dates"]],
            ["District filter", filters.get("district") or "All"],
            ["Review status filter", filters.get("review_status") or "All"],
            ["Normalized name search", filters.get("search") or "None"],
            *[["Limitation", item] for item in overview["limitations"]]],
        "FPO Records": [RECORD_COLUMNS, *record_rows(records, sources)],
        "Source Register": [["Source ID", "Title", "Publisher", "Original URL", "Publication date",
            "Retrieval date", "Reference period", "PDF SHA-256"],
            *[[s.id, s.title, s.publisher, s.original_url, s.publication_date, s.retrieval_date,
                s.reference_period_notes, s.source_sha256] for s in sources]],
        "Evidence Register": [["Record ID", "Source ID", "PDF page", "Source row", "Raw FPO name",
            "Raw registration date", "Normalized registration date", "Possible duplicate/conflict"],
            *[[r.id, r.source_id, r.evidence_page, r.evidence_row, r.raw_fpo_name,
                r.raw_registration_date, r.normalized_registration_date, r.duplicate_flag] for r in records]],
        "Review Queue": [["Record ID", "FPO name", "District", "Review status", "Review notes"],
            *[[r.id, r.normalized_fpo_name, r.district, r.review_status, "; ".join(r.review_notes)]
                for r in records if r.review_status in {"extracted", "needs_review"}]],
        "Audit History": [["Event ID", "Record ID", "Action", "Previous status", "New status",
            "Reviewer (self-reported)", "Reason", "Timestamp"],
            *[[e["id"], e["record_id"], e["review_decision"], e["previous_status"], e["new_status"],
                e["reviewer"], e["reason"], e["timestamp"]] for e in events]],
        "Data Dictionary": [["Field", "Meaning"],
            ["Record ID", "Persistent research row identifier, not a unique-organization assertion"],
            ["Original FPO name", "Source row value before normalization"],
            ["Normalized FPO name", "Structured research value; not automatic verification"],
            ["Original registration date", "Date text as printed in the source row"],
            ["Normalized registration date", "Blank when not reported or unresolved"],
            ["Review status", "Extracted, needs_review, human_verified or rejected as stored"],
            ["Possible duplicate/conflict", "Candidate flag, not a confirmed merge"],
            ["PDF page / Source row", "Evidence locator; source document excluded"],
            ["Formula-like text", "Prefixed with apostrophe on export only; database unchanged"],
            ["Source rights", "Original PDF and stored excerpts excluded; redistribution rights unresolved"]]}
    if not events:
        sheets["Audit History"].append(["No review events recorded"])
    for name, rows in sheets.items():
        sheet = workbook.create_sheet(name)
        sheet.freeze_panes = "A2"
        for row in rows:
            sheet.append([xlsx_cell(value) for value in row])
        sheet.auto_filter.ref = sheet.dimensions
        sheet.row_dimensions[1].height = 28
        for cell in sheet[1]:
            cell.fill = PatternFill("solid", fgColor=FOREST)
            cell.font = Font(color="FFFFFF", bold=True)
        for column in sheet.columns:
            letter = column[0].column_letter
            width = min(62, max(16, max(len(str(cell.value or "")) for cell in column[: min(len(column), 100)]) + 3))
            sheet.column_dimensions[letter].width = width
            for cell in column[1:]:
                cell.alignment = Alignment(vertical="top", wrap_text=True)
                if isinstance(cell.value, str):
                    cell.data_type = "s"
                elif isinstance(cell.value, datetime):
                    cell.number_format = "yyyy-mm-dd hh:mm:ss"
                elif isinstance(cell.value, date):
                    cell.number_format = "yyyy-mm-dd"
        for row in sheet.iter_rows(min_row=2):
            visual_lines = max(math.ceil(len(str(cell.value or "")) / max(1, sheet.column_dimensions[cell.column_letter].width - 2))
                for cell in row)
            sheet.row_dimensions[row[0].row].height = min(72, max(21, visual_lines * 15))
            if row[0].row % 2 == 0:
                for cell in row:
                    cell.fill = PatternFill("solid", fgColor="F5F2EA")
    output = io.BytesIO()
    workbook.save(output)
    return output.getvalue()
