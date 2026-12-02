"""API representations keep nullable evidence distinct from zero or empty strings."""

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict


class FromOrm(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class SourceOut(FromOrm):
    id: str
    title: str
    publisher: str
    original_url: str
    publication_date: date | None
    retrieval_date: date
    source_sha256: str
    reference_period_notes: str


class RecordOut(FromOrm):
    id: int
    source_id: str
    state: str | None
    district: str | None
    raw_fpo_name: str | None
    normalized_fpo_name: str | None
    raw_registration_date: str | None
    normalized_registration_date: date | None
    evidence_page: str
    evidence_row: str
    source_excerpt: str | None
    raw_values: dict
    review_status: str
    duplicate_flag: bool
    review_notes: list
    created_at: datetime
    updated_at: datetime


class ImportOut(FromOrm):
    id: int
    source_id: str
    input_sha256: str
    imported_at: datetime
    record_count: int
    inserted_count: int
    skipped_count: int
    error_information: str | None
