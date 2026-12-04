"""Private, review-only workbook generation for extracted FPO candidates."""

from __future__ import annotations

from collections import Counter
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

from .document_preview import CandidateRecord, ExtractionPreview


def _safe(value: object) -> object:
    """Prevent spreadsheet formula execution when a source value is exported."""
    if isinstance(value, str) and value[:1] in {"=", "+", "-", "@"}:
        return "'" + value
    return value


def _primary(candidate: CandidateRecord) -> str:
    classes = {match.classification for match in candidate.comparisons}
    if "exact_repeated_claim" in classes:
        return "A exact repeated claim"
    if "conflicting_candidate" in classes:
        return "D conflicting candidate"
    if "overlapping_source_location" in classes:
        return "B existing source-location overlap"
    if "potential_organization_duplicate" in classes:
        return "C potential organization duplicate"
    if candidate.quality_issues:
        return "F insufficient comparison evidence"
    return "E candidate not represented in persisted sample"


def write_candidate_workbook(preview: ExtractionPreview, path: str | Path) -> Path:
    """Write an ignored local workbook without contact/address excerpts."""
    candidates = preview.candidates
    classifications = Counter(_primary(candidate) for candidate in candidates)
    districts = Counter(candidate.district or "[unresolved]" for candidate in candidates)
    workbook = Workbook()
    summary = workbook.active
    summary.title = "Candidate Summary"
    rows = [
        ("Report status", "Private extraction review; not persisted or human verified"),
        ("Source ID", preview.source_id),
        ("Source title", preview.source_title),
        ("Input filename", preview.filename),
        ("Input format", preview.format),
        ("Candidate rows extracted", len(candidates)),
        ("Candidates with existing comparison leads", sum(bool(c.comparisons) for c in candidates)),
        ("Source-location overlap leads", sum(any(m.classification == "overlapping_source_location" for m in c.comparisons) for c in candidates)),
        ("Potential organization duplicate leads", sum(any(m.classification == "potential_organization_duplicate" for m in c.comparisons) for c in candidates)),
        ("Unresolved field issues", sum(len(c.quality_issues) for c in candidates)),
        ("Unresolved values", sum(len(c.unresolved_values) for c in candidates)),
        ("Extraction warning rows", sum(bool(c.extraction_warnings) for c in candidates)),
        ("Persisted records changed", 0),
        ("Human verification events created", 0),
    ]
    summary.append(("Metric", "Value"))
    for row in rows:
        summary.append(tuple(_safe(value) for value in row))
    summary.append(())
    summary.append(("Primary classification", "Count"))
    for label, count in sorted(classifications.items()):
        summary.append((label, count))
    summary.append(())
    summary.append(("District label", "Candidate count"))
    for district, count in sorted(districts.items()):
        summary.append((district, count))

    extracted = workbook.create_sheet("Extracted Candidates")
    extracted.append(("Candidate ID", "Primary classification", "Source ID", "PDF page", "Printed row", "Original organization name", "Normalized organization name", "Original district", "Original registration date", "Normalized registration date", "Warnings", "Unresolved values", "Comparison assessment"))
    for candidate in candidates:
        extracted.append(tuple(_safe(value) for value in (
            candidate.candidate_id, _primary(candidate), candidate.source_id, candidate.evidence_page,
            candidate.evidence_row, candidate.original_organization_name, candidate.normalized_organization_name,
            candidate.district, candidate.original_registration_date, candidate.normalized_registration_date,
            "; ".join(candidate.extraction_warnings), "; ".join(candidate.unresolved_values), candidate.comparison_assessment)))

    matches = workbook.create_sheet("Existing Record Matches")
    matches.append(("Candidate ID", "Classification", "Existing record ID", "Matching fields", "Differing fields", "Evidence references", "Reason", "Unresolved questions", "Recommended human review step"))
    for candidate in candidates:
        for match in candidate.comparisons:
            matches.append(tuple(_safe(value) for value in (match.candidate_id, match.classification, match.existing_record_id,
                ", ".join(match.matching_fields), ", ".join(match.differing_fields), "; ".join(match.evidence_references),
                match.reason, "; ".join(match.unresolved_questions), match.recommended_review_step)))

    additional = workbook.create_sheet("Additional Candidate Rows")
    additional.append(("Candidate ID", "Primary classification", "District", "PDF page", "Printed row", "Organization name", "Registration date", "Review priority"))
    for candidate in candidates:
        if not candidate.comparisons:
            additional.append((candidate.candidate_id, _primary(candidate), candidate.district, candidate.evidence_page,
                candidate.evidence_row, candidate.original_organization_name, candidate.original_registration_date,
                "High — unresolved field" if candidate.quality_issues else "Normal — confirm source evidence"))

    issues = workbook.create_sheet("Reconciliation Issues")
    issues.append(("Candidate ID", "Classification", "Existing record ID", "Issue", "Action"))
    for candidate in candidates:
        for match in candidate.comparisons:
            issues.append((candidate.candidate_id, match.classification, match.existing_record_id, match.reason, match.recommended_review_step))

    quality = workbook.create_sheet("Data Quality Issues")
    quality.append(("Candidate ID", "Field", "Code", "Category", "Message", "Original value"))
    for candidate in candidates:
        for issue in candidate.quality_issues:
            original = candidate.raw_values.get(issue.field) if issue.field in candidate.raw_values else None
            quality.append((candidate.candidate_id, issue.field, issue.code, issue.category, issue.message, _safe(original)))

    provenance = workbook.create_sheet("Source Provenance")
    provenance.append(("Source ID", "Source title", "Input filename", "Format", "Candidate count", "Candidate locators", "Persistence state", "Rights state"))
    provenance.append((preview.source_id, preview.source_title, preview.filename, preview.format, len(candidates),
        "PDF page and printed row preserved per candidate", "Preview only; no database writes", "Redistribution rights unresolved"))

    checklist = workbook.create_sheet("Human Review Checklist")
    checklist.append(("Priority", "Review action", "Completion state"))
    for row in (
        ("1", "Inspect all unresolved registration dates against the original PDF page and printed row", "Pending"),
        ("2", "Compare existing source-location overlaps and preserve both raw claims until resolved", "Pending"),
        ("3", "Confirm organization names, district labels and legal identity; identical names are not proof", "Pending"),
        ("4", "Confirm whether additional candidates are distinct from persisted records", "Pending"),
        ("5", "Record source-rights decision before redistribution or any external processing", "Pending"),
        ("6", "Only after authorization, prepare an isolated test-copy import; never use the genuine database", "Pending"),
    ):
        checklist.append(row)

    for sheet in workbook.worksheets:
        _style(sheet)
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(output)
    return output


def _style(sheet) -> None:
    sheet.freeze_panes = "A2"
    sheet.sheet_view.zoomScale = 85
    sheet.auto_filter.ref = sheet.dimensions
    for cell in sheet[1]:
        cell.fill = PatternFill("solid", fgColor="173A52")
        cell.font = Font(color="FFFFFF", bold=True)
        cell.alignment = Alignment(vertical="center", wrap_text=True)
    for row in sheet.iter_rows(min_row=2):
        sheet.row_dimensions[row[0].row].height = 34
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)
    for column in sheet.columns:
        letter = column[0].column_letter
        sheet.column_dimensions[letter].width = min(max(max(len(str(cell.value or "")) for cell in column) + 2, 12), 55)
