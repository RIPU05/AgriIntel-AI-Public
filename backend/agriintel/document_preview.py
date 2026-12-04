"""Bounded, read-only document extraction preview and record reconciliation."""

from __future__ import annotations

import csv
import hashlib
import json
import re
from dataclasses import dataclass
from datetime import datetime
from difflib import SequenceMatcher
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import BadZipFile, ZipFile

from openpyxl import load_workbook
from pydantic import BaseModel, ConfigDict, Field
from pypdf import PdfReader
from sqlalchemy import or_, select

from . import imports, models
from .pdf_extract import extract_page


MAX_BYTES = {".csv": 10 * 1024 * 1024, ".xlsx": 10 * 1024 * 1024, ".pdf": 20 * 1024 * 1024}
MAX_ROWS = 500
MAX_PAGES = 50
MAX_ARCHIVE_ENTRIES = 250
MAX_ARCHIVE_UNCOMPRESSED = 50 * 1024 * 1024
REQUIRED_COLUMNS = ("page_number", "row_number", "state", "district", "fpo_name", "registration_date")


class PreviewError(ValueError):
    """A safe, user-facing extraction validation error."""


class QualityIssue(BaseModel):
    model_config = ConfigDict(extra="forbid")
    field: str
    code: str
    message: str
    category: str = "data_quality"


class CandidateMatch(BaseModel):
    model_config = ConfigDict(extra="forbid")
    classification: str
    existing_record_id: int
    candidate_id: str
    matching_fields: list[str]
    differing_fields: list[str]
    evidence_references: list[str]
    reason: str
    unresolved_questions: list[str]
    recommended_review_step: str


class CandidateRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")
    candidate_id: str
    original_organization_name: str | None
    normalized_organization_name: str | None
    district: str | None
    original_registration_date: str | None
    normalized_registration_date: str | None
    source_id: str
    source_title: str
    evidence_page: str | None
    evidence_row: str | None
    raw_values: dict[str, str | None]
    extraction_warnings: list[str]
    unresolved_values: list[str]
    quality_issues: list[QualityIssue]
    potential_duplicate_indicators: list[str]
    comparison_assessment: str
    comparisons: list[CandidateMatch]


class ExtractionReadiness(BaseModel):
    model_config = ConfigDict(extra="forbid")
    enabled: bool
    data_context: str
    supported_formats: list[str]
    source_specific_capabilities: list[str]
    limits: dict[str, int]
    limitations: list[str]


class ExtractionPreview(BaseModel):
    model_config = ConfigDict(extra="forbid")
    source_id: str
    source_title: str
    filename: str
    format: str
    candidate_count: int
    candidates: list[CandidateRecord]
    limitations: list[str]
    persistence: str = "preview_only"


def readiness(*, loopback: bool) -> ExtractionReadiness:
    return ExtractionReadiness(
        enabled=loopback,
        data_context="local_loopback_preview" if loopback else "disabled",
        supported_formats=["PDF", "CSV", "XLSX"],
        source_specific_capabilities=["Registered SFAC PDF row layout", "Registered reviewed CSV", "Registered reviewed XLSX"],
        limits={"max_bytes_pdf": MAX_BYTES[".pdf"], "max_bytes_structured": MAX_BYTES[".csv"], "max_rows": MAX_ROWS, "max_pages": MAX_PAGES},
        limitations=[
            "Preview is in-memory and is never a persistent import.",
            "PDF support is limited to the registered source-specific text layout; scanned PDFs and OCR are unsupported.",
            "No unrestricted URL fetching, arbitrary filesystem access or public upload path is enabled.",
            "Candidates are extracted claims, not human-verified records.",
        ],
    )


def _normalize(value: object) -> str | None:
    if value is None:
        return None
    normalized = re.sub(r"\s+", " ", str(value)).strip()
    return normalized or None


def _date_value(raw: str | None) -> tuple[str | None, str | None]:
    value = _normalize(raw)
    if not value:
        return None, "Registration date is missing; no value was guessed"
    if re.fullmatch(r"\d{1,2}/\d{1,2}/\d{2,4}", value):
        first, second = (int(part) for part in value.split("/", 2)[:2])
        if first <= 12 and second <= 12:
            return None, "Registration date is ambiguous between day/month order"
    for pattern in ("%d.%b.%y", "%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(value, pattern).date().isoformat(), None
        except ValueError:
            continue
    return None, "Registration date could not be normalized"


def _safe_archive(path: Path) -> None:
    try:
        with ZipFile(path) as archive:
            infos = archive.infolist()
            if len(infos) > MAX_ARCHIVE_ENTRIES:
                raise PreviewError("XLSX archive contains too many entries")
            total = 0
            for info in infos:
                name = info.filename.replace("\\", "/")
                if name.startswith("/") or ".." in Path(name).parts:
                    raise PreviewError("XLSX archive contains an unsafe path")
                total += info.file_size
                if total > MAX_ARCHIVE_UNCOMPRESSED:
                    raise PreviewError("XLSX archive exceeds the uncompressed safety limit")
                if info.compress_size and info.file_size / info.compress_size > 1000:
                    raise PreviewError("XLSX archive compression ratio is unsafe")
    except BadZipFile as exc:
        raise PreviewError("Malformed XLSX archive") from exc


def _validate_file(path: Path, filename: str) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix not in MAX_BYTES:
        raise PreviewError("Unsupported document type; use PDF, CSV or XLSX")
    size = path.stat().st_size
    if not size:
        raise PreviewError("Document is empty")
    if size > MAX_BYTES[suffix]:
        raise PreviewError(f"Document exceeds the {MAX_BYTES[suffix]} byte safety limit")
    if suffix == ".xlsx":
        _safe_archive(path)
    return suffix


def _structured_rows(path: Path, suffix: str) -> list[dict[str, str | None]]:
    if suffix == ".csv":
        try:
            with path.open(newline="", encoding="utf-8-sig") as stream:
                reader = csv.DictReader(stream)
                if reader.fieldnames is None or not set(REQUIRED_COLUMNS) <= set(reader.fieldnames):
                    raise PreviewError(f"Required columns: {', '.join(REQUIRED_COLUMNS)}")
                rows = [{key: _normalize(value) for key, value in row.items()} for row in reader]
        except UnicodeDecodeError as exc:
            raise PreviewError("CSV must be UTF-8 encoded") from exc
    else:
        try:
            workbook = load_workbook(path, read_only=False, data_only=False)
        except (BadZipFile, ValueError) as exc:
            raise PreviewError("Malformed XLSX workbook") from exc
        try:
            sheet = workbook.active
            values = sheet.iter_rows(values_only=False)
            headers = [str(cell.value).strip() if cell.value is not None else "" for cell in next(values)]
            if not set(REQUIRED_COLUMNS) <= set(headers):
                raise PreviewError(f"Required columns: {', '.join(REQUIRED_COLUMNS)}")
            rows = []
            for row in values:
                if any(cell.data_type == "f" for cell in row):
                    workbook.close()
                    raise PreviewError("Spreadsheet formulas are not accepted for preview")
                rows.append({key: _normalize(cell.value) for key, cell in zip(headers, row)})
        except StopIteration:
            raise PreviewError("Spreadsheet has no header row")
        finally:
            workbook.close()
    if len(rows) > MAX_ROWS:
        raise PreviewError(f"Document exceeds the {MAX_ROWS} row safety limit")
    return rows


def _raw_fingerprint(raw: dict[str, str | None]) -> str:
    return hashlib.sha256(json.dumps([raw.get("page_number"), raw.get("row_number"), raw], sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def _candidate(raw: dict[str, str | None], *, source_id: str, source_title: str, page: str | None = None, row: str | None = None, notes: list[str] | None = None) -> CandidateRecord:
    page = page or raw.get("page_number")
    row = row or raw.get("row_number")
    original_name = _normalize(raw.get("fpo_name"))
    name = original_name
    raw_date = _normalize(raw.get("registration_date"))
    normalized_date, date_issue = _date_value(raw_date)
    warnings = list(notes or [])
    unresolved: list[str] = []
    issues: list[QualityIssue] = []
    if date_issue:
        unresolved.append(date_issue)
        issues.append(QualityIssue(field="registration_date", code="unresolved_date", message=date_issue, category="data_quality"))
    for field, label in (("fpo_name", "organization name"), ("district", "district")):
        if not _normalize(raw.get(field)):
            message = f"{label.capitalize()} is missing; no value was guessed"
            unresolved.append(message)
            issues.append(QualityIssue(field=field, code="missing_required", message=message))
    if not page or not row:
        issues.append(QualityIssue(field="evidence_locator", code="missing_locator", message="Source page and row locator are incomplete", category="extraction_warning"))
        warnings.append("Evidence locator is incomplete")
    if raw.get("extraction_notes"):
        warnings.append(_normalize(raw["extraction_notes"]) or "Extraction warning")
    return CandidateRecord(candidate_id="candidate-pending", original_organization_name=original_name,
        normalized_organization_name=name, district=_normalize(raw.get("district")),
        original_registration_date=raw_date, normalized_registration_date=normalized_date,
        source_id=source_id, source_title=source_title, evidence_page=page, evidence_row=row,
        raw_values=raw, extraction_warnings=warnings, unresolved_values=unresolved,
        quality_issues=issues, potential_duplicate_indicators=[], comparison_assessment="Not compared yet.", comparisons=[])


def _pdf_candidates(path: Path, source_id: str, source_title: str) -> list[CandidateRecord]:
    try:
        imports.check_source_file(path, source_id=source_id)
        reader = PdfReader(path)
    except Exception as exc:
        if isinstance(exc, PreviewError):
            raise
        raise PreviewError("PDF does not match the registered source fingerprint") from exc
    if len(reader.pages) > MAX_PAGES:
        raise PreviewError(f"PDF exceeds the {MAX_PAGES} page safety limit")
    extracted = []
    for page_number, page in enumerate(reader.pages, 1):
        text = page.extract_text() or ""
        if "FPO Name" in text:
            extracted.extend(extract_page(text, page_number))
    if not extracted:
        raise PreviewError("Unsupported PDF layout or scanned document; OCR and generic PDF extraction are unavailable")
    candidates = []
    for item in extracted[:MAX_ROWS]:
        raw = {"page_number": str(item.page_number), "row_number": str(item.row_number), "state": "Rajasthan",
            "district": item.district, "fpo_name": item.fpo_name, "registration_date": item.registration_date,
            "source_excerpt": item.raw_row_text, "extraction_notes": "; ".join(item.issues) or None}
        candidates.append(_candidate(raw, source_id=source_id, source_title=source_title, notes=list(item.issues)))
    return candidates


def _matches(session, candidate: CandidateRecord) -> list[CandidateMatch]:
    name = candidate.normalized_organization_name
    district = candidate.district
    existing = session.scalars(select(models.FpoRecord).where(models.FpoRecord.source_id == candidate.source_id,
        or_(models.FpoRecord.evidence_page == (candidate.evidence_page or ""),
            models.FpoRecord.normalized_fpo_name == name,
            models.FpoRecord.district == district))).all()
    matches: list[CandidateMatch] = []
    for record in existing:
        same_locator = record.evidence_page == candidate.evidence_page and record.evidence_row == candidate.evidence_row
        same_name = bool(name and record.normalized_fpo_name and name.casefold() == record.normalized_fpo_name.casefold())
        same_district = bool(district and record.district and district.casefold() == record.district.casefold())
        same_date = bool(candidate.normalized_registration_date and record.normalized_registration_date and candidate.normalized_registration_date == record.normalized_registration_date.isoformat())
        differing = []
        if not same_name: differing.append("organization_name")
        if not same_district: differing.append("district")
        if not same_date: differing.append("registration_date")
        if same_locator and _raw_fingerprint(candidate.raw_values) == record.claim_sha256:
            classification, reason = "exact_repeated_claim", "Source locator and complete raw claim fingerprint match an existing record."
        elif same_locator:
            classification, reason = "overlapping_source_location", "The source page and row locator match, but the raw row structure differs; preserve both claims for review."
        elif same_name and same_district and candidate.normalized_registration_date and record.normalized_registration_date and not same_date:
            classification, reason = "conflicting_candidate", "Name and district align while registration dates differ; the claims conflict and require source inspection."
        elif same_name and same_district:
            classification, reason = "potential_organization_duplicate", "Normalized name and district align, but identical names do not prove identical legal organizations."
        elif name and record.normalized_fpo_name and SequenceMatcher(None, name.casefold(), record.normalized_fpo_name.casefold()).ratio() >= 0.86 and same_district:
            classification, reason = "potential_organization_duplicate", "Names are similar and districts align; this is a comparison lead, not a verified identity match."
        else:
            continue
        matches.append(CandidateMatch(classification=classification, existing_record_id=record.id, candidate_id=candidate.candidate_id,
            matching_fields=[field for field, matched in (("source_id", True), ("evidence_locator", same_locator), ("organization_name", same_name), ("district", same_district), ("registration_date", same_date)) if matched],
            differing_fields=differing, evidence_references=[f"existing record {record.id}: source {record.source_id}, page {record.evidence_page}, row {record.evidence_row}"],
            reason=reason, unresolved_questions=["Does the source location represent a repeated extraction or a separate claim?"],
            recommended_review_step="Inspect the original source location and retain or resolve the candidate through the human review workflow."))
    return matches


def _reconcile(session, candidates: list[CandidateRecord]) -> list[CandidateRecord]:
    result = []
    for index, candidate in enumerate(candidates, 1):
        candidate = candidate.model_copy(update={"candidate_id": f"candidate-{index}"})
        comparisons = [match.model_copy(update={"candidate_id": candidate.candidate_id}) for match in _matches(session, candidate)]
        indicators = sorted({match.classification for match in comparisons})
        assessment = ("Comparison lead(s) identified; no merge or identity decision was made." if comparisons else
            "Insufficient comparison evidence; no existing record met the deterministic comparison rules.")
        result.append(candidate.model_copy(update={"comparisons": comparisons, "potential_duplicate_indicators": indicators,
            "comparison_assessment": assessment}))
    return result


def preview(path: Path, *, filename: str, source_id: str, session) -> ExtractionPreview:
    source = imports.SOURCES.get(source_id)
    if source is None:
        raise PreviewError("Registered source context is required")
    suffix = _validate_file(path, filename)
    if suffix == ".pdf":
        candidates = _pdf_candidates(path, source_id, source.title)
    else:
        candidates = [_candidate(raw, source_id=source_id, source_title=source.title) for raw in _structured_rows(path, suffix)]
    if not candidates:
        raise PreviewError("Document produced no candidate records")
    return ExtractionPreview(source_id=source_id, source_title=source.title, filename=Path(filename).name,
        format=suffix[1:].upper(), candidate_count=len(candidates), candidates=_reconcile(session, candidates),
        limitations=["Candidate rows are not persisted or human verified.", "Normalization is deterministic and leaves ambiguous or invalid values unresolved.", "Comparison classes identify review candidates; no merge or accuracy decision is automatic."])
