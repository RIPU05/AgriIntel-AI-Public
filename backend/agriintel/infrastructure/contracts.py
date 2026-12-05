"""Shared contracts and conservative utilities for infrastructure candidates."""

from __future__ import annotations

import hashlib
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field
from pypdf import PdfReader


class InfrastructureExtractionError(ValueError):
    """Raised when an audited source structure or fingerprint is not met."""


class SourceArtifact(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_id: str
    source_path: str
    source_sha256: str
    source_bytes: int
    pdf_page_count: int
    reference_period: str | None = None
    selected_physical_pages: list[int] = Field(default_factory=list)
    selected_printed_pages: list[int] = Field(default_factory=list)


class ExtractionIssue(BaseModel):
    model_config = ConfigDict(extra="forbid")

    severity: Literal["warning", "quality"]
    code: str
    detail: str
    source_locator: str | None = None


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def verify_pdf_artifact(path: str | Path, *, source_id: str, expected_sha256: str, expected_pages: int, reference_period: str | None = None, selected_physical_pages: list[int] | None = None, selected_printed_pages: list[int] | None = None) -> SourceArtifact:
    """Verify an already-acquired PDF without extracting its rows."""
    source_path = Path(path)
    if not source_path.is_file():
        raise InfrastructureExtractionError(f"Source file does not exist: {source_path}")
    actual_hash = sha256_file(source_path)
    if actual_hash != expected_sha256.upper():
        raise InfrastructureExtractionError(f"Source SHA-256 mismatch: expected {expected_sha256}, got {actual_hash}")
    try:
        page_count = len(PdfReader(str(source_path)).pages)
    except Exception as exc:  # pragma: no cover - pypdf supplies the concrete error
        raise InfrastructureExtractionError(f"Source is not a readable PDF: {source_path}") from exc
    if page_count != expected_pages:
        raise InfrastructureExtractionError(f"Source page-count mismatch: expected {expected_pages}, got {page_count}")
    return SourceArtifact(
        source_id=source_id, source_path=str(source_path), source_sha256=actual_hash,
        source_bytes=source_path.stat().st_size, pdf_page_count=page_count,
        reference_period=reference_period, selected_physical_pages=selected_physical_pages or [],
        selected_printed_pages=selected_printed_pages or [],
    )


_MISSING = {"", "-", "—", "–", "...", "NA", "N/A", "NE", "NR", "NOT REPORTED"}


def parse_decimal_value(value: str | None) -> tuple[Decimal | None, str | None]:
    """Return Decimal plus a stable issue code; a dash is never converted to zero."""
    original = "" if value is None else value.strip()
    if original.upper() in _MISSING:
        return None, "missing_or_unresolved_numeric_value"
    try:
        return Decimal(original.replace(",", "")), None
    except InvalidOperation as exc:
        raise InfrastructureExtractionError(f"Unparseable numeric value: {original!r}") from exc


def safe_cell_value(value: object) -> object:
    """Make workbook cells safe from formula injection without changing numbers."""
    if isinstance(value, (list, tuple, set)):
        return " | ".join(str(item) for item in value)
    if isinstance(value, dict):
        return " | ".join(f"{key}={item}" for key, item in value.items())
    if isinstance(value, str) and value[:1] in {"=", "+", "-", "@"}:
        return "'" + value
    return value
