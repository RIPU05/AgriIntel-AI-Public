"""API representations keep nullable evidence distinct from zero or empty strings."""

from datetime import date, datetime
from decimal import Decimal

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

ReviewStatusFilter = Literal["extracted", "needs_review", "human_verified", "rejected"]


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


class ImportSubmissionResult(ImportOut):
    already_imported: bool


class CatalogSource(BaseModel):
    id: str
    title: str
    publisher: str
    original_url: str
    expected_pdf_sha256: str
    access_method: str
    publication_date: date | None
    reference_period_notes: str
    original_format: Literal["PDF"]
    domain: Literal["Historical FPO records"]
    extraction_support: Literal["reviewed_csv_xlsx_with_matched_pdf"]
    input_formats: list[str]
    district_parameter_supported: bool
    limitations: list[str]


class IngestionReadiness(BaseModel):
    state: Literal["read_only", "migration_required", "local_ingestion_available"]
    schema_compatible: bool
    writes_enabled: bool
    prerequisites: list[str]
    data_context: Literal["local_research", "isolated_test_copy"]
    source_supported: bool


class ReportFilters(BaseModel):
    model_config = ConfigDict(extra="forbid")
    district: str | None = Field(default=None, max_length=200)
    review_status: ReviewStatusFilter | None = None
    search: str | None = Field(default=None, max_length=200)


class ExportRequest(ReportFilters):
    format: Literal["csv", "xlsx"]
    confirmed: Literal[True]


class ReportSummary(BaseModel):
    record_rows: int
    district_counts: dict[str, int]
    source_counts: dict[str, int]
    review_status_counts: dict[str, int]
    unresolved_registration_dates: int
    possible_duplicate_rows: int
    related_import_runs: int
    domain: str
    limitations: list[str]


class ExportReadiness(BaseModel):
    enabled: bool
    state: Literal["read_only", "local_export_available"]
    data_context: Literal["local_research", "isolated_test_copy"]
    prerequisites: list[str]
    max_rows: int
    formats: list[str]


class Correction(BaseModel):
    normalized_fpo_name: str | None = Field(default=None, max_length=500)
    normalized_registration_date: date | None = None
    district: str | None = Field(default=None, max_length=200)


class ReviewRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    action: Literal["request_review", "correct", "approve", "reject", "resolve_duplicate"]
    reviewer: str | None = Field(default=None, min_length=1, max_length=200)
    reason: str = Field(min_length=1, max_length=2000)
    evidence_checked: bool
    expected_status: Literal["extracted", "needs_review", "human_verified", "rejected"]
    expected_updated_at: datetime
    corrections: Correction | None = None


class ReviewReadiness(BaseModel):
    state: Literal["read_only", "migration_required", "local_review_available"]
    schema_compatible: bool
    writes_enabled: bool
    prerequisites: list[str]
    reviewer_identity: Literal["self_reported", "authenticated_operator"]
    data_context: Literal["local_research", "isolated_test_copy"]
    actions_by_status: dict[str, list[str]]
    transitions: dict[str, dict[str, str]]


class VerificationEventOut(FromOrm):
    id: int
    record_id: int
    reviewer: str
    review_decision: str
    reason: str
    previous_status: str
    new_status: str
    previous_values: dict | None
    corrected_values: dict | None
    evidence_checked: bool | None
    timestamp: datetime


class ReviewResult(BaseModel):
    record: RecordOut
    event: VerificationEventOut


class QueueItem(RecordOut):
    review_reason: str | None


class EvidenceOut(BaseModel):
    record: RecordOut
    source: SourceOut


CropReviewStatus = Literal["extracted", "needs_review", "human_verified", "rejected"]
CropGeography = Literal["district", "state_total", "all"]
CropCategoryLevel = Literal["individual", "combined", "all"]


class CropReadiness(BaseModel):
    state: Literal["crop_schema_not_installed", "empty", "synthetic_test_dataset", "authorized_genuine_dataset", "database_unavailable", "incompatible_schema", "restricted_dataset_access"]
    schema_installed: bool
    observation_count: int
    data_context: Literal["none", "synthetic", "genuine_restricted", "genuine_authorized"]
    writes_enabled: bool
    prerequisites: list[str]


class CropObservationOut(BaseModel):
    id: int
    source_id: str
    source_title: str
    publisher: str
    original_url: str
    source_sha256: str
    state: str
    original_district_name: str
    normalized_district_name: str
    original_crop_name: str
    normalized_crop_name: str
    season: str
    statistical_measure: str
    reference_period: str
    original_numeric_value: str | None
    parsed_numeric_value: Decimal | None
    original_unit: str | None
    normalized_unit: str | None
    physical_pdf_page: int
    printed_page: int | None
    table_identifier: str
    table_title: str
    row_locator: str
    column_locator: str
    extraction_warnings: list[str]
    quality_issues: list[str]
    row_type: Literal["district", "state_total"]
    review_status: CropReviewStatus


class CropCoverageOut(BaseModel):
    values: list[str]


class CropStatisticsOut(BaseModel):
    count: int
    total: Decimal | None
    unit: str | None
    filters: dict[str, str | None]
    limitations: list[str]


class CropPublishedTotalOut(BaseModel):
    crop_name: str
    value: Decimal | None
    original_numeric_value: str | None
    unit: str | None
    reference_period: str
    source_id: str
    evidence_page: int
    row_locator: str
    column_locator: str


MarketGeography = Literal["district", "state", "all"]
MarketCategoryLevel = Literal["individual", "combined", "all"]


class MarketReadiness(BaseModel):
    state: Literal["market_schema_not_installed", "empty", "synthetic_test_dataset", "authorized_genuine_dataset", "restricted_dataset_access", "database_unavailable", "incompatible_schema"]
    schema_installed: bool
    observation_count: int
    data_context: Literal["none", "synthetic", "genuine_restricted", "genuine_authorized"]
    writes_enabled: bool
    prerequisites: list[str]


class MarketArrivalOut(BaseModel):
    id: int
    source_id: str
    source_title: str
    publisher: str
    original_url: str
    source_sha256: str
    reference_period: str
    state: str
    original_district_label: str
    normalized_district_label: str
    historical_geographic_scope: str
    original_commodity_label: str
    normalized_commodity_label: str
    commodity_aggregation_level: Literal["individual", "published_total"]
    statistical_measure: str
    original_numeric_value: str | None
    parsed_decimal_value: Decimal | None
    original_measurement_unit: str | None
    normalized_unit: str | None
    geographic_aggregation_level: Literal["district", "state"]
    physical_pdf_page: int
    printed_page: int
    table_identifier: str
    table_title: str
    section_title: str
    row_locator: str
    column_locator: str
    extraction_warnings: list[str]
    quality_issues: list[str]
    review_status: ReviewStatusFilter


class MarketCoverageOut(BaseModel):
    values: list[str]


class MarketStatisticsOut(BaseModel):
    observation_count: int
    district_coverage: int
    commodity_coverage: int
    reference_period_coverage: int
    unresolved_value_count: int
    review_status_counts: dict[str, int]
    compatible_district_comparisons: list[dict]
    published_total_comparisons: list[dict]
    filters: dict[str, str | None]
    limitations: list[str]


class MarketPublishedTotalOut(BaseModel):
    commodity_label: str
    value: Decimal | None
    original_numeric_value: str | None
    unit: str | None
    reference_period: str
    source_id: str
    evidence_page: int
    row_locator: str
    column_locator: str


InfrastructureReviewStatus = Literal["extracted", "needs_review", "human_verified", "rejected"]


class InfrastructureReadiness(BaseModel):
    state: Literal["infrastructure_schema_not_installed", "empty", "synthetic_test_dataset", "authorized_genuine_dataset", "restricted_source_access", "database_unavailable", "incompatible_schema"]
    schema_installed: bool
    observation_count: int
    data_context: Literal["none", "synthetic", "genuine_restricted", "genuine_authorized"]
    writes_enabled: bool
    prerequisites: list[str]


class InfrastructureWarehouseOut(BaseModel):
    id: int
    source_id: str
    source_title: str
    publisher: str
    original_url: str
    source_sha256: str
    source_row_number: int
    original_warehouse_location: str | None
    normalized_warehouse_location: str | None
    original_district_label: str | None
    normalized_district_label: str | None
    state: str
    facility_classification: str
    reference_date: str | None
    physical_pdf_page: int
    printed_page: int | None
    evidence_locator: str
    extraction_warnings: list[str]
    quality_issues: list[str]
    review_status: InfrastructureReviewStatus


class InfrastructureColdStorageOut(BaseModel):
    id: int
    source_id: str
    source_title: str
    publisher: str
    original_url: str
    source_sha256: str
    reference_period: str
    state: str
    district: str | None
    geographic_aggregation_level: Literal["state", "district"]
    facility_category: str
    statistical_measure: str
    original_numeric_value: str | None
    parsed_decimal_value: Decimal | None
    original_measurement_unit: str | None
    normalized_measurement_unit: str | None
    statistical_category_level: str | None
    physical_pdf_page: int
    printed_page: int | None
    table_section_locator: str
    row_locator: str
    column_locator: str
    extraction_warnings: list[str]
    quality_issues: list[str]
    review_status: InfrastructureReviewStatus


class InfrastructureProjectOut(BaseModel):
    id: int
    source_id: str
    source_title: str
    publisher: str
    original_url: str
    source_sha256: str
    original_project_name: str | None
    official_project_identifier: str | None
    original_district_label: str | None
    normalized_district_label: str | None
    state: str
    original_project_category: str
    reference_date: str
    original_project_cost: str | None
    parsed_project_cost: Decimal | None
    original_revised_grant: str | None
    parsed_revised_grant: Decimal | None
    original_monetary_unit: str
    normalized_monetary_unit: str
    original_reported_status: str | None
    normalized_project_status: Literal["completed", "under_implementation", "unknown"]
    physical_pdf_page: int
    printed_page: int | None
    row_locator: str
    extraction_warnings: list[str]
    quality_issues: list[str]
    review_status: InfrastructureReviewStatus


class InfrastructureCoverageOut(BaseModel):
    values: list[str]


class InfrastructureStatisticsOut(BaseModel):
    warehouse_directory_records: int
    warehouse_directory_districts: int
    cold_storage_observations: int
    project_records: int
    project_status_counts: dict[str, int]
    unresolved_value_count: int
    review_status_counts: dict[str, int]
    limitations: list[str]
