"""Conservative, reviewable extraction from the registered SFAC PDF."""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass, replace
from pathlib import Path

from pypdf import PdfReader

from .imports import check_source_file


ROW_START = re.compile(r"(?m)^(\d{1,2}) Rajasthan (?=\S)")
LEGAL_FORM = re.compile(r"\nProducer Company\s+U[O0-9]", re.S)
INSTITUTION_END = re.compile(r"\([A-Z]{3,6}\)\n")
DATE = re.compile(r"\n(?P<date>\d{1,2}\.[A-Za-z\ufffd]{3}\.?\d{2})\b")
DISTRICT = re.compile(r"^\d{1,2} Rajasthan (?P<district>.*?) (?=Pulses Programme|Vegetable\s+Initiative|National\s+Demonstration|NFSM-)", re.S)
HEADERS = ("page_number", "row_number", "state", "district", "fpo_name", "registration_date", "source_excerpt", "extraction_notes")


@dataclass(frozen=True)
class Candidate:
    page_number: int
    row_number: int
    raw_row_text: str
    district: str | None
    fpo_name: str | None
    registration_date: str | None
    issues: tuple[str, ...]

    def csv_row(self) -> dict[str, str]:
        # The excerpt excludes the address/contact columns that follow the date.
        date_at = self.raw_row_text.find("\n" + self.registration_date) if self.registration_date else -1
        excerpt = self.raw_row_text[:date_at + len(self.registration_date) + 1] if date_at >= 0 else self.raw_row_text.split("\nProducer Company", 1)[0]
        return dict(page_number=str(self.page_number), row_number=str(self.row_number), state="Rajasthan",
                    district=self.district or "", fpo_name=self.fpo_name or "",
                    registration_date=self.registration_date or "", source_excerpt=excerpt,
                    extraction_notes="; ".join(self.issues))


def extract_page(text: str, page_number: int) -> list[Candidate]:
    starts = list(ROW_START.finditer(text))
    candidates = []
    for index, start in enumerate(starts):
        raw = text[start.start():starts[index + 1].start() if index + 1 < len(starts) else len(text)]
        # Page 1 has the heading after the table; exclude it from the final row.
        raw = raw.split("\nList of FPOs Promoted", 1)[0]
        district_match = DISTRICT.search(raw)
        legal_match = LEGAL_FORM.search(raw)
        institution_ends = list(INSTITUTION_END.finditer(raw[:legal_match.start()])) if legal_match else []
        date_match = DATE.search(raw)
        issues = []
        if not district_match:
            issues.append("District boundary uncertain")
        if not legal_match or not institution_ends:
            issues.append("FPO name boundary uncertain")
        if not date_match:
            issues.append("Registration date missing or extraction damaged")
        district = re.sub(r"\s+", " ", district_match.group("district")).strip() if district_match else None
        name = re.sub(r"\s+", " ", raw[institution_ends[-1].end():legal_match.start()]).strip() if legal_match and institution_ends else None
        value = date_match.group("date") if date_match else None
        if value and "\ufffd" in value:
            issues.append("Registration date glyph damaged")
        candidates.append(Candidate(page_number, int(start.group(1)), raw, district, name, value, tuple(issues)))
    return candidates


def extract_pdf(path: str | Path, *, source_id: str) -> list[Candidate]:
    check_source_file(path, source_id=source_id)
    reader = PdfReader(path)
    candidates = [candidate for number, page in enumerate(reader.pages, 1)
            if "FPO Name" in (page.extract_text() or "")
            for candidate in extract_page(page.extract_text() or "", number)]
    return flag_row_sequence(candidates)


def flag_row_sequence(candidates: list[Candidate]) -> list[Candidate]:
    result = []
    prior = 0
    for candidate in candidates:
        if candidate.row_number != prior + 1:
            candidate = replace(candidate, issues=(*candidate.issues, f"Row sequence uncertain after S. No. {prior}"))
        result.append(candidate)
        prior = candidate.row_number
    return result


def write_review_csv(candidates: list[Candidate], path: str | Path) -> None:
    """Write a local derivative for explicit manual corrections before import."""
    with Path(path).open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=HEADERS)
        writer.writeheader()
        writer.writerows(candidate.csv_row() for candidate in candidates)
