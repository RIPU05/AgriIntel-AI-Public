"""Persistent source-backed FPO research and import audit tables."""

from datetime import date, datetime, timezone

from decimal import Decimal

from sqlalchemy import Boolean, CheckConstraint, Date, DateTime, ForeignKey, Integer, JSON, Numeric, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


def utc_now():
    return datetime.now(timezone.utc)


class Source(Base):
    __tablename__ = "sources"
    id: Mapped[str] = mapped_column(String(100), primary_key=True)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    publisher: Mapped[str] = mapped_column(Text, nullable=False)
    original_url: Mapped[str] = mapped_column(Text, nullable=False)
    publication_date: Mapped[date | None] = mapped_column(Date)
    retrieval_date: Mapped[date] = mapped_column(Date, nullable=False)
    source_sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    reference_period_notes: Mapped[str] = mapped_column(Text, nullable=False)


class FpoRecord(Base):
    __tablename__ = "fpo_records"
    __table_args__ = (
        UniqueConstraint("source_id", "claim_sha256"),
        CheckConstraint("review_status IN ('extracted','needs_review','human_verified','rejected')"),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    source_id: Mapped[str] = mapped_column(ForeignKey("sources.id"), nullable=False)
    state: Mapped[str | None] = mapped_column(Text)
    district: Mapped[str | None] = mapped_column(Text)
    raw_fpo_name: Mapped[str | None] = mapped_column(Text)
    normalized_fpo_name: Mapped[str | None] = mapped_column(Text)
    raw_registration_date: Mapped[str | None] = mapped_column(Text)
    normalized_registration_date: Mapped[date | None] = mapped_column(Date)
    evidence_page: Mapped[str] = mapped_column(String(30), nullable=False)
    evidence_row: Mapped[str] = mapped_column(String(30), nullable=False)
    source_excerpt: Mapped[str | None] = mapped_column(Text)
    raw_values: Mapped[dict] = mapped_column(JSON, nullable=False)
    review_status: Mapped[str] = mapped_column(String(30), nullable=False)
    duplicate_flag: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    review_notes: Mapped[list] = mapped_column(JSON, nullable=False)
    claim_sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)
    source: Mapped[Source] = relationship()


class MarketArrivalImportRun(Base):
    """Domain-specific import audit for guarded market-arrival persistence."""

    __tablename__ = "market_arrival_import_runs"
    __table_args__ = (UniqueConstraint("source_id", "input_sha256"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    source_id: Mapped[str] = mapped_column(ForeignKey("sources.id"), nullable=False)
    input_sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    imported_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    record_count: Mapped[int] = mapped_column(Integer, nullable=False)
    inserted_count: Mapped[int] = mapped_column(Integer, nullable=False)
    skipped_count: Mapped[int] = mapped_column(Integer, nullable=False)
    conflicting_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    error_information: Mapped[str | None] = mapped_column(Text)
    source: Mapped[Source] = relationship()


class MarketArrival(Base):
    """Persisted annual district-level market-arrival claim."""

    __tablename__ = "market_arrivals"
    __table_args__ = (
        UniqueConstraint("source_id", "claim_sha256"),
        CheckConstraint("review_status IN ('extracted','needs_review','human_verified','rejected')"),
        CheckConstraint("geographic_aggregation_level IN ('district','state')"),
        CheckConstraint("commodity_aggregation_level IN ('individual','published_total')"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    source_id: Mapped[str] = mapped_column(ForeignKey("sources.id"), nullable=False)
    import_run_id: Mapped[int] = mapped_column(ForeignKey("market_arrival_import_runs.id"), nullable=False)
    source_sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    reference_period: Mapped[str] = mapped_column(String(30), nullable=False)
    state: Mapped[str] = mapped_column(Text, nullable=False)
    original_district_label: Mapped[str] = mapped_column(Text, nullable=False)
    normalized_district_label: Mapped[str] = mapped_column(Text, nullable=False)
    historical_geographic_scope: Mapped[str] = mapped_column(Text, nullable=False)
    original_commodity_label: Mapped[str] = mapped_column(Text, nullable=False)
    normalized_commodity_label: Mapped[str] = mapped_column(Text, nullable=False)
    commodity_aggregation_level: Mapped[str] = mapped_column(String(30), nullable=False)
    statistical_measure: Mapped[str] = mapped_column(String(50), nullable=False)
    original_numeric_value: Mapped[str | None] = mapped_column(Text)
    parsed_decimal_value: Mapped[Decimal | None] = mapped_column(Numeric(20, 4))
    parsed_decimal_text: Mapped[str | None] = mapped_column(Text)
    original_measurement_unit: Mapped[str | None] = mapped_column(String(50))
    normalized_unit: Mapped[str | None] = mapped_column(String(50))
    geographic_aggregation_level: Mapped[str] = mapped_column(String(30), nullable=False)
    physical_pdf_page: Mapped[int] = mapped_column(Integer, nullable=False)
    printed_page: Mapped[int] = mapped_column(Integer, nullable=False)
    table_identifier: Mapped[str] = mapped_column(String(100), nullable=False)
    table_title: Mapped[str] = mapped_column(Text, nullable=False)
    section_title: Mapped[str] = mapped_column(Text, nullable=False)
    row_locator: Mapped[str] = mapped_column(Text, nullable=False)
    column_locator: Mapped[str] = mapped_column(Text, nullable=False)
    logical_cell_key: Mapped[str] = mapped_column(String(500), nullable=False)
    raw_values: Mapped[dict] = mapped_column(JSON, nullable=False)
    extraction_warnings: Mapped[list] = mapped_column(JSON, nullable=False)
    quality_issues: Mapped[list] = mapped_column(JSON, nullable=False)
    review_status: Mapped[str] = mapped_column(String(30), nullable=False)
    claim_sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    source: Mapped[Source] = relationship()
    import_run: Mapped[MarketArrivalImportRun] = relationship()


class ImportRun(Base):
    __tablename__ = "import_runs"
    __table_args__ = (UniqueConstraint("source_id", "input_sha256"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    source_id: Mapped[str] = mapped_column(ForeignKey("sources.id"), nullable=False)
    input_sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    imported_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    record_count: Mapped[int] = mapped_column(Integer, nullable=False)
    inserted_count: Mapped[int] = mapped_column(Integer, nullable=False)
    skipped_count: Mapped[int] = mapped_column(Integer, nullable=False)
    error_information: Mapped[str | None] = mapped_column(Text)


class VerificationEvent(Base):
    __tablename__ = "verification_events"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    record_id: Mapped[int] = mapped_column(ForeignKey("fpo_records.id"), nullable=False)
    reviewer: Mapped[str] = mapped_column(Text, nullable=False)
    review_decision: Mapped[str] = mapped_column(String(30), nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    previous_status: Mapped[str] = mapped_column(String(30), nullable=False)
    new_status: Mapped[str] = mapped_column(String(30), nullable=False)
    previous_values: Mapped[dict | None] = mapped_column(JSON)
    corrected_values: Mapped[dict | None] = mapped_column(JSON)
    evidence_checked: Mapped[bool | None] = mapped_column(Boolean)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class CropStatistic(Base):
    """Persisted crop claim; installed only by the explicit crop-schema migration."""

    __tablename__ = "crop_statistics"
    __table_args__ = (
        UniqueConstraint("source_id", "claim_sha256"),
        CheckConstraint("review_status IN ('extracted','needs_review','human_verified','rejected')"),
        CheckConstraint("row_type IN ('district','state_total')"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    source_id: Mapped[str] = mapped_column(ForeignKey("sources.id"), nullable=False)
    state: Mapped[str] = mapped_column(Text, nullable=False)
    original_district_name: Mapped[str] = mapped_column(Text, nullable=False)
    normalized_district_name: Mapped[str] = mapped_column(Text, nullable=False)
    original_crop_name: Mapped[str] = mapped_column(Text, nullable=False)
    normalized_crop_name: Mapped[str] = mapped_column(Text, nullable=False)
    season: Mapped[str] = mapped_column(String(30), nullable=False)
    statistical_measure: Mapped[str] = mapped_column(String(30), nullable=False)
    reference_period: Mapped[str] = mapped_column(String(30), nullable=False)
    original_numeric_value: Mapped[str | None] = mapped_column(Text)
    parsed_numeric_value: Mapped[Decimal | None] = mapped_column(Numeric(20, 4))
    original_unit: Mapped[str | None] = mapped_column(String(30))
    normalized_unit: Mapped[str | None] = mapped_column(String(30))
    physical_pdf_page: Mapped[int] = mapped_column(Integer, nullable=False)
    printed_page: Mapped[int | None] = mapped_column(Integer)
    table_identifier: Mapped[str] = mapped_column(String(100), nullable=False)
    table_title: Mapped[str] = mapped_column(Text, nullable=False)
    row_locator: Mapped[str] = mapped_column(Text, nullable=False)
    column_locator: Mapped[str] = mapped_column(Text, nullable=False)
    row_type: Mapped[str] = mapped_column(String(30), nullable=False)
    raw_values: Mapped[dict] = mapped_column(JSON, nullable=False)
    quality_issues: Mapped[list] = mapped_column(JSON, nullable=False)
    review_status: Mapped[str] = mapped_column(String(30), nullable=False)
    claim_sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    source: Mapped[Source] = relationship()


class InfrastructureImportRun(Base):
    """Import audit shared by the three infrastructure observation families."""

    __tablename__ = "infrastructure_import_runs"
    __table_args__ = (UniqueConstraint("source_id", "input_sha256"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    source_id: Mapped[str] = mapped_column(ForeignKey("sources.id"), nullable=False)
    input_sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    imported_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    record_count: Mapped[int] = mapped_column(Integer, nullable=False)
    inserted_count: Mapped[int] = mapped_column(Integer, nullable=False)
    skipped_count: Mapped[int] = mapped_column(Integer, nullable=False)
    conflicting_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    rejected_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    error_information: Mapped[str | None] = mapped_column(Text)
    source: Mapped[Source] = relationship()


class InfrastructureWarehouse(Base):
    """A privacy-minimized warehouse directory observation, not a verified facility."""

    __tablename__ = "infrastructure_warehouses"
    __table_args__ = (UniqueConstraint("source_id", "claim_sha256"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    source_id: Mapped[str] = mapped_column(ForeignKey("sources.id"), nullable=False)
    import_run_id: Mapped[int] = mapped_column(ForeignKey("infrastructure_import_runs.id"), nullable=False)
    source_sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    source_row_number: Mapped[int] = mapped_column(Integer, nullable=False)
    original_warehouse_location: Mapped[str | None] = mapped_column(Text)
    normalized_warehouse_location: Mapped[str | None] = mapped_column(Text)
    original_district_label: Mapped[str | None] = mapped_column(Text)
    normalized_district_label: Mapped[str | None] = mapped_column(Text)
    state: Mapped[str] = mapped_column(Text, nullable=False)
    facility_classification: Mapped[str] = mapped_column(String(50), nullable=False)
    reference_date: Mapped[str | None] = mapped_column(String(30))
    physical_pdf_page: Mapped[int] = mapped_column(Integer, nullable=False)
    printed_page: Mapped[int | None] = mapped_column(Integer)
    evidence_locator: Mapped[str] = mapped_column(Text, nullable=False)
    extraction_warnings: Mapped[list] = mapped_column(JSON, nullable=False)
    quality_issues: Mapped[list] = mapped_column(JSON, nullable=False)
    review_status: Mapped[str] = mapped_column(String(30), nullable=False)
    claim_sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    source: Mapped[Source] = relationship()


class InfrastructureColdStorageStatistic(Base):
    """A historical cold-storage statistic kept separate from facility records."""

    __tablename__ = "infrastructure_cold_storage_statistics"
    __table_args__ = (UniqueConstraint("source_id", "claim_sha256"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    source_id: Mapped[str] = mapped_column(ForeignKey("sources.id"), nullable=False)
    import_run_id: Mapped[int] = mapped_column(ForeignKey("infrastructure_import_runs.id"), nullable=False)
    source_sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    reference_period: Mapped[str] = mapped_column(String(30), nullable=False)
    state: Mapped[str] = mapped_column(Text, nullable=False)
    district: Mapped[str | None] = mapped_column(Text)
    geographic_aggregation_level: Mapped[str] = mapped_column(String(30), nullable=False)
    facility_category: Mapped[str] = mapped_column(Text, nullable=False)
    statistical_measure: Mapped[str] = mapped_column(String(50), nullable=False)
    original_numeric_value: Mapped[str | None] = mapped_column(Text)
    parsed_decimal_text: Mapped[str | None] = mapped_column(Text)
    original_measurement_unit: Mapped[str | None] = mapped_column(String(50))
    normalized_measurement_unit: Mapped[str | None] = mapped_column(String(50))
    statistical_category_level: Mapped[str | None] = mapped_column(String(50))
    physical_pdf_page: Mapped[int] = mapped_column(Integer, nullable=False)
    printed_page: Mapped[int | None] = mapped_column(Integer)
    table_section_locator: Mapped[str] = mapped_column(Text, nullable=False)
    row_locator: Mapped[str] = mapped_column(Text, nullable=False)
    column_locator: Mapped[str] = mapped_column(Text, nullable=False)
    extraction_warnings: Mapped[list] = mapped_column(JSON, nullable=False)
    quality_issues: Mapped[list] = mapped_column(JSON, nullable=False)
    review_status: Mapped[str] = mapped_column(String(30), nullable=False)
    claim_sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    source: Mapped[Source] = relationship()


class InfrastructureProject(Base):
    """A development-project observation, never an operational facility claim."""

    __tablename__ = "infrastructure_projects"
    __table_args__ = (UniqueConstraint("source_id", "claim_sha256"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    source_id: Mapped[str] = mapped_column(ForeignKey("sources.id"), nullable=False)
    import_run_id: Mapped[int] = mapped_column(ForeignKey("infrastructure_import_runs.id"), nullable=False)
    source_sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    original_project_name: Mapped[str | None] = mapped_column(Text)
    official_project_identifier: Mapped[str | None] = mapped_column(Text)
    original_district_label: Mapped[str | None] = mapped_column(Text)
    normalized_district_label: Mapped[str | None] = mapped_column(Text)
    state: Mapped[str] = mapped_column(Text, nullable=False)
    original_project_category: Mapped[str] = mapped_column(Text, nullable=False)
    reference_date: Mapped[str] = mapped_column(String(30), nullable=False)
    original_project_cost: Mapped[str | None] = mapped_column(Text)
    parsed_project_cost_text: Mapped[str | None] = mapped_column(Text)
    original_revised_grant: Mapped[str | None] = mapped_column(Text)
    parsed_revised_grant_text: Mapped[str | None] = mapped_column(Text)
    original_monetary_unit: Mapped[str] = mapped_column(String(50), nullable=False)
    normalized_monetary_unit: Mapped[str] = mapped_column(String(50), nullable=False)
    original_reported_status: Mapped[str | None] = mapped_column(Text)
    normalized_project_status: Mapped[str] = mapped_column(String(30), nullable=False)
    physical_pdf_page: Mapped[int] = mapped_column(Integer, nullable=False)
    printed_page: Mapped[int | None] = mapped_column(Integer)
    row_locator: Mapped[str] = mapped_column(Text, nullable=False)
    extraction_warnings: Mapped[list] = mapped_column(JSON, nullable=False)
    quality_issues: Mapped[list] = mapped_column(JSON, nullable=False)
    review_status: Mapped[str] = mapped_column(String(30), nullable=False)
    claim_sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    source: Mapped[Source] = relationship()
