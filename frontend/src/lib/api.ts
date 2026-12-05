/** Typed server-only boundary for the local FastAPI v1 contract. */
import { operatorHeaders } from "@/lib/operator-auth";
export type ReviewStatus = "extracted" | "needs_review" | "human_verified" | "rejected";

export type CropReviewStatus = ReviewStatus;
export type CropGeography = "district" | "state_total" | "all";
export type CropCategoryLevel = "individual" | "combined" | "all";

export interface Source {
  id: string;
  title: string;
  publisher: string;
  original_url: string;
  publication_date: string | null;
  retrieval_date: string;
  source_sha256: string;
  reference_period_notes: string;
}

export interface FpoRecord {
  id: number;
  source_id: string;
  state: string | null;
  district: string | null;
  raw_fpo_name: string | null;
  normalized_fpo_name: string | null;
  raw_registration_date: string | null;
  normalized_registration_date: string | null;
  evidence_page: string;
  evidence_row: string;
  source_excerpt: string | null;
  raw_values: Record<string, unknown>;
  review_status: ReviewStatus;
  duplicate_flag: boolean;
  review_notes: string[];
  created_at: string;
  updated_at: string;
}

export interface Evidence { record: FpoRecord; source: Source }

export interface QueueItem extends FpoRecord { review_reason: string | null }

export type ReviewAction = "request_review" | "correct" | "approve" | "reject" | "resolve_duplicate";

export interface ReviewReadiness {
  state: "read_only" | "migration_required" | "local_review_available";
  schema_compatible: boolean;
  writes_enabled: boolean;
  prerequisites: string[];
  reviewer_identity: "self_reported" | "authenticated_operator";
  data_context: "local_research" | "isolated_test_copy";
  actions_by_status: Record<ReviewStatus, ReviewAction[]>;
  transitions: Record<ReviewAction, Partial<Record<ReviewStatus, ReviewStatus>>>;
}

export interface ReviewSubmission {
  action: ReviewAction;
  reviewer?: string;
  reason: string;
  evidence_checked: boolean;
  expected_status: ReviewStatus;
  expected_updated_at: string;
  corrections?: Partial<Pick<FpoRecord, "normalized_fpo_name" | "normalized_registration_date" | "district">>;
}

export interface VerificationEvent {
  id: number;
  record_id: number;
  reviewer: string;
  review_decision: string;
  reason: string;
  previous_status: string;
  new_status: string;
  previous_values: Record<string, unknown> | null;
  corrected_values: Record<string, unknown> | null;
  evidence_checked: boolean | null;
  timestamp: string;
}

export interface ReviewResult { record: FpoRecord; event: VerificationEvent }

export interface CatalogSource {
  id: string; title: string; publisher: string; original_url: string;
  expected_pdf_sha256: string; access_method: string; publication_date: string | null;
  reference_period_notes: string; original_format: "PDF"; domain: "Historical FPO records";
  extraction_support: "reviewed_csv_xlsx_with_matched_pdf"; input_formats: string[];
  district_parameter_supported: boolean; limitations: string[];
}

export interface ImportRun {
  id: number; source_id: string; input_sha256: string; imported_at: string;
  record_count: number; inserted_count: number; skipped_count: number;
  error_information: string | null;
}

export interface ImportSubmissionResult extends ImportRun { already_imported: boolean }

export interface IngestionReadiness {
  state: "read_only" | "migration_required" | "local_ingestion_available";
  schema_compatible: boolean; writes_enabled: boolean; prerequisites: string[];
  data_context: "local_research" | "isolated_test_copy"; source_supported: boolean;
}

export interface ExtractionReadiness {
  enabled: boolean; data_context: string; supported_formats: string[];
  source_specific_capabilities: string[]; limits: Record<string, number>; limitations: string[];
}
export interface QualityIssue { field: string; code: string; message: string; category: string; }
export interface CandidateMatch {
  classification: string; existing_record_id: number; candidate_id: string;
  matching_fields: string[]; differing_fields: string[]; evidence_references: string[];
  reason: string; unresolved_questions: string[]; recommended_review_step: string;
}
export interface CandidateRecord {
  candidate_id: string; original_organization_name: string | null; normalized_organization_name: string | null;
  district: string | null; original_registration_date: string | null; normalized_registration_date: string | null;
  source_id: string; source_title: string; evidence_page: string | null; evidence_row: string | null;
  raw_values: Record<string, string | null>; extraction_warnings: string[]; unresolved_values: string[];
  quality_issues: QualityIssue[]; potential_duplicate_indicators: string[]; comparison_assessment: string; comparisons: CandidateMatch[];
}
export interface ExtractionPreview {
  source_id: string; source_title: string; filename: string; format: string; candidate_count: number;
  candidates: CandidateRecord[]; limitations: string[]; persistence: "preview_only";
}

export interface ReportSummary {
  record_rows: number; district_counts: Record<string, number>;
  source_counts: Record<string, number>; review_status_counts: Record<string, number>;
  unresolved_registration_dates: number; possible_duplicate_rows: number;
  related_import_runs: number; domain: string; limitations: string[];
}

export interface ExportReadiness {
  enabled: boolean; state: "read_only" | "local_export_available";
  data_context: "local_research" | "isolated_test_copy";
  prerequisites: string[]; max_rows: number; formats: string[];
}

export interface AIReadiness {
  enabled: boolean; state: "disabled" | "test_provider_available" | "openai_configured";
  provider: "none" | "test" | "openai"; model: string | null;
  data_context: "local_research" | "synthetic_fixture";
  prerequisites: string[]; live_provider_verified: boolean;
}

export interface CropReadiness {
  state: "crop_schema_not_installed" | "empty" | "synthetic_test_dataset" | "authorized_genuine_dataset" | "restricted_dataset_access" | "incompatible_schema" | "database_unavailable";
  schema_installed: boolean;
  observation_count: number;
  data_context: "none" | "synthetic" | "genuine_restricted" | "genuine_authorized";
  writes_enabled: boolean;
  prerequisites: string[];
}

export interface CropObservation {
  id: number; source_id: string; source_title: string; publisher: string; original_url: string; source_sha256: string;
  state: string; original_district_name: string; normalized_district_name: string;
  original_crop_name: string; normalized_crop_name: string; season: string; statistical_measure: string;
  reference_period: string; original_numeric_value: string | null; parsed_numeric_value: string | null;
  original_unit: string | null; normalized_unit: string | null; physical_pdf_page: number; printed_page: number | null;
  table_identifier: string; table_title: string; row_locator: string; column_locator: string;
  extraction_warnings: string[]; quality_issues: string[]; row_type: "district" | "state_total"; review_status: CropReviewStatus;
}

export interface CropCoverage { values: string[] }
export interface CropStatistics { count: number; total: string | null; unit: string | null; filters: Record<string, string | null>; limitations: string[] }
export interface CropPublishedTotal { crop_name: string; value: string | null; original_numeric_value: string | null; unit: string | null; reference_period: string; source_id: string; evidence_page: number; row_locator: string; column_locator: string }
export interface CropObservationQuery {
  district?: string; crop?: string; category?: string; reference_period?: string; season?: string;
  statistical_measure?: string; unit?: string; source_id?: string; geography?: CropGeography;
  category_level?: CropCategoryLevel; review_status?: CropReviewStatus; limit?: number; offset?: number;
}

export type MarketGeography = "district" | "state" | "all";
export type MarketCategoryLevel = "individual" | "combined" | "all";

export interface MarketReadiness {
  state: "market_schema_not_installed" | "empty" | "synthetic_test_dataset" | "authorized_genuine_dataset" | "restricted_dataset_access" | "database_unavailable" | "incompatible_schema";
  schema_installed: boolean; observation_count: number;
  data_context: "none" | "synthetic" | "genuine_restricted" | "genuine_authorized";
  writes_enabled: boolean; prerequisites: string[];
}
export interface MarketArrival {
  id: number; source_id: string; source_title: string; publisher: string; original_url: string; source_sha256: string;
  reference_period: string; state: string; original_district_label: string; normalized_district_label: string;
  historical_geographic_scope: string; original_commodity_label: string; normalized_commodity_label: string;
  commodity_aggregation_level: "individual" | "published_total"; statistical_measure: string;
  original_numeric_value: string | null; parsed_numeric_value: string | null;
  original_measurement_unit: string | null; normalized_unit: string | null;
  geographic_aggregation_level: "district" | "state"; physical_pdf_page: number; printed_page: number;
  table_identifier: string; table_title: string; section_title: string; row_locator: string; column_locator: string;
  extraction_warnings: string[]; quality_issues: string[]; review_status: ReviewStatus;
}
export interface MarketCoverage { values: string[] }
export interface MarketComparison { commodity: string; reference_period: string; district_count: number; district_sum: string; published_total: string; difference: string; status: "match" | "discrepancy" }
export interface MarketStatistics { observation_count: number; district_coverage: number; commodity_coverage: number; reference_period_coverage: number; unresolved_value_count: number; review_status_counts: Record<string, number>; compatible_district_comparisons: MarketComparison[]; published_total_comparisons: MarketComparison[]; filters: Record<string, string | null>; limitations: string[] }
export interface MarketPublishedTotal { commodity_label: string; value: string | null; original_numeric_value: string | null; unit: string | null; reference_period: string; source_id: string; evidence_page: number; row_locator: string; column_locator: string }
export interface MarketArrivalQuery {
  district?: string; commodity?: string; category?: string; reference_period?: string; unit?: string;
  statistical_measure?: string; source_id?: string; geography?: MarketGeography; category_level?: MarketCategoryLevel;
  review_status?: ReviewStatus; limit?: number; offset?: number;
}

export type InfrastructureReviewStatus = ReviewStatus;
export type InfrastructureKind = "warehouses" | "cold-storage" | "projects";
export interface InfrastructureReadiness {
  state: "infrastructure_schema_not_installed" | "empty" | "synthetic_test_dataset" | "authorized_genuine_dataset" | "restricted_source_access" | "database_unavailable" | "incompatible_schema";
  schema_installed: boolean; observation_count: number;
  data_context: "none" | "synthetic" | "genuine_restricted" | "genuine_authorized";
  writes_enabled: boolean; prerequisites: string[];
}
export interface InfrastructureWarehouse {
  id: number; source_id: string; source_title: string; publisher: string; original_url: string; source_sha256: string;
  source_row_number: number; original_warehouse_location: string | null; normalized_warehouse_location: string | null;
  original_district_label: string | null; normalized_district_label: string | null; state: string;
  facility_classification: string; reference_date: string | null; physical_pdf_page: number; printed_page: number | null;
  evidence_locator: string; extraction_warnings: string[]; quality_issues: string[]; review_status: InfrastructureReviewStatus;
}
export interface InfrastructureColdStorage {
  id: number; source_id: string; source_title: string; publisher: string; original_url: string; source_sha256: string;
  reference_period: string; state: string; district: string | null; geographic_aggregation_level: "state" | "district";
  facility_category: string; statistical_measure: string; original_numeric_value: string | null; parsed_decimal_value: string | null;
  original_measurement_unit: string | null; normalized_measurement_unit: string | null; statistical_category_level: string | null;
  physical_pdf_page: number; printed_page: number | null; table_section_locator: string; row_locator: string; column_locator: string;
  extraction_warnings: string[]; quality_issues: string[]; review_status: InfrastructureReviewStatus;
}
export interface InfrastructureProject {
  id: number; source_id: string; source_title: string; publisher: string; original_url: string; source_sha256: string;
  original_project_name: string | null; official_project_identifier: string | null; original_district_label: string | null;
  normalized_district_label: string | null; state: string; original_project_category: string; reference_date: string;
  original_project_cost: string | null; parsed_project_cost: string | null; original_revised_grant: string | null;
  parsed_revised_grant: string | null; original_monetary_unit: string; normalized_monetary_unit: string;
  original_reported_status: string | null; normalized_project_status: "completed" | "under_implementation" | "unknown";
  physical_pdf_page: number; printed_page: number | null; row_locator: string; extraction_warnings: string[];
  quality_issues: string[]; review_status: InfrastructureReviewStatus;
}
export interface InfrastructureCoverage { values: string[] }
export interface InfrastructureStatistics {
  warehouse_directory_records: number; warehouse_directory_districts: number; cold_storage_observations: number;
  project_records: number; project_status_counts: Record<string, number>; unresolved_value_count: number;
  review_status_counts: Record<string, number>; limitations: string[];
}
export interface InfrastructureQuery {
  district?: string; location?: string; category?: string; source_id?: string; reference_date?: string;
  review_status?: InfrastructureReviewStatus; state?: string; measure?: string; reference_period?: string;
  unit?: string; geography?: string; project_status?: string; limit?: number; offset?: number;
}
export type ResearchIntent = "record_discovery" | "name_search" | "district_comparison" | "review_distribution" | "unresolved_values" | "source_provenance" | "potential_duplicates" | "dataset_limitations" | "evidence_inspection" | "research_gaps" | "unsupported";
export interface ResearchReference { domain: "fpo" | "crop" | "market" | "warehouse" | "cold_storage" | "project"; record_id: number; source_id: string; label: string; locator: string; }
export interface ResearchFinding { kind: "observation" | "limitation" | "unresolved" | "recommendation"; text: string; references: ResearchReference[]; }
export interface ResearchMetric { label: string; value: number; note: string | null; }
export interface ResearchReadiness { enabled: boolean; response_mode: "deterministic_offline"; model_dependent_available: boolean; dataset_scope: string; data_context: "genuine" | "synthetic" | "mixed" | "empty"; capabilities: string[]; limitations: string[]; }
export interface ResearchResponse {
  question: string; intent: ResearchIntent; response_mode: "deterministic_offline" | "test_provider" | "live_model"; abstained: boolean;
  answer_summary: string; findings: ResearchFinding[]; metrics: ResearchMetric[]; evidence_references: ResearchReference[];
  unresolved_questions: string[]; limitations: string[]; suggested_followups: string[];
}
export interface AIFact { id: string; label: string; value: string }
export interface AIFinding { kind: "source_observation" | "interpretation" | "unresolved"; text: string; evidence_ids: string[] }
export interface AISuggestion { field: "normalized_fpo_name" | "normalized_registration_date" | "district"; proposed_value: string; reason: string; evidence_ids: string[] }
export interface AIAnalysisResponse {
  provider: "test" | "openai"; model: string; test_output: boolean; record_id: number; source_id: string; facts: AIFact[];
  analysis: { summary: string; observations: AIFinding[]; inconsistencies: AIFinding[]; unresolved_questions: AIFinding[];
    suggestions: AISuggestion[]; limitations: string[]; human_review_steps: string[]; abstained: boolean };
  usage_input_tokens: number | null; usage_output_tokens: number | null;
}

export interface ReportQuery { district?: string; review_status?: ReviewStatus; search?: string }

export interface ReviewQueueQuery {
  district?: string;
  review_status?: "extracted" | "needs_review";
  limit?: number;
  offset?: number;
}

export interface RecordQuery {
  district?: string;
  review_status?: ReviewStatus;
  search?: string;
  limit?: number;
  offset?: number;
}

export class ApiError extends Error {
  constructor(public readonly status: number, message: string) {
    super(message);
    this.name = "ApiError";
  }
}

function baseUrl(): string {
  if (typeof window !== "undefined") throw new Error("The research API client is server-only.");
  const configured = process.env.AGRIINTEL_API_BASE_URL ?? "http://127.0.0.1:8000";
  const url = new URL(configured);
  if (url.protocol !== "http:" || !["127.0.0.1", "localhost", "[::1]"].includes(url.hostname)) {
    throw new Error("The research API must be configured on loopback for this local workspace.");
  }
  return url.origin;
}

async function get<T>(path: string, params?: object): Promise<T> {
  const url = new URL(path, baseUrl());
  if (params) {
    for (const [key, value] of Object.entries(params)) {
      if (value !== undefined && value !== "") url.searchParams.set(key, String(value));
    }
  }
  let response: Response;
  try {
    response = await fetch(url, { cache: "no-store", headers: await operatorHeaders() });
  } catch {
    throw new ApiError(0, "The local research API is unavailable.");
  }
  if (!response.ok) throw new ApiError(response.status, `Research API request failed (${response.status}).`);
  return (await response.json()) as T;
}

export const researchApi = {
  records: (query: RecordQuery = {}) => get<FpoRecord[]>("/api/v1/records", query),
  record: (id: number) => get<FpoRecord>(`/api/v1/records/${encodeURIComponent(id)}`),
  evidence: (id: number) => get<Evidence>(`/api/v1/records/${encodeURIComponent(id)}/evidence`),
  history: (id: number) => get<VerificationEvent[]>(`/api/v1/records/${encodeURIComponent(id)}/history`),
  sources: () => get<Source[]>("/api/v1/sources"),
  source: (id: string) => get<Source>(`/api/v1/sources/${encodeURIComponent(id)}`),
  districts: () => get<string[]>("/api/v1/districts"),
  reviewReadiness: () => get<ReviewReadiness>("/api/v1/review/readiness"),
  reviewQueue: (query: ReviewQueueQuery = {}) => get<QueueItem[]>("/api/v1/review/queue", query),
  sourceCatalogue: () => get<CatalogSource[]>("/api/v1/source-catalogue"),
  catalogueSource: (id: string) => get<CatalogSource>(`/api/v1/source-catalogue/${encodeURIComponent(id)}`),
  importHistory: () => get<ImportRun[]>("/api/v1/imports"),
  ingestionReadiness: (sourceId: string) => get<IngestionReadiness>("/api/v1/ingestion/readiness", { source_id: sourceId }),
  extractionReadiness: () => get<ExtractionReadiness>("/api/v1/extraction/readiness"),
  reportSummary: (query: ReportQuery = {}) => get<ReportSummary>("/api/v1/reports/summary", query),
  exportReadiness: () => get<ExportReadiness>("/api/v1/reports/readiness"),
  aiReadiness: () => get<AIReadiness>("/api/v1/ai/readiness"),
  cropReadiness: () => get<CropReadiness>("/api/v1/crops/readiness"),
  cropObservations: (query: CropObservationQuery = {}) => get<CropObservation[]>("/api/v1/crops/observations", query),
  cropObservation: (id: number) => get<CropObservation>(`/api/v1/crops/observations/${encodeURIComponent(id)}`),
  cropEvidence: (id: number) => get<CropObservation>(`/api/v1/crops/observations/${encodeURIComponent(id)}/evidence`),
  cropDistricts: () => get<CropCoverage>("/api/v1/crops/districts"),
  cropCategories: () => get<CropCoverage>("/api/v1/crops/categories"),
  cropStatistics: (query: Pick<CropObservationQuery, "crop" | "district" | "reference_period" | "season" | "statistical_measure" | "unit">) => get<CropStatistics>("/api/v1/crops/statistics", query),
  cropPublishedTotals: (query: Pick<CropObservationQuery, "crop" | "reference_period"> = {}) => get<CropPublishedTotal[]>("/api/v1/crops/published-totals", query),
  marketReadiness: () => get<MarketReadiness>("/api/v1/markets/readiness"),
  marketArrivals: (query: MarketArrivalQuery = {}) => get<MarketArrival[]>("/api/v1/markets/arrivals", query),
  marketArrival: (id: number) => get<MarketArrival>(`/api/v1/markets/arrivals/${encodeURIComponent(id)}`),
  marketEvidence: (id: number) => get<MarketArrival>(`/api/v1/markets/arrivals/${encodeURIComponent(id)}/evidence`),
  marketDistricts: () => get<MarketCoverage>("/api/v1/markets/districts"),
  marketCommodities: () => get<MarketCoverage>("/api/v1/markets/commodities"),
  marketStatistics: (query: MarketArrivalQuery = {}) => get<MarketStatistics>("/api/v1/markets/statistics", query),
  marketPublishedTotals: (query: Pick<MarketArrivalQuery, "commodity" | "reference_period"> = {}) => get<MarketPublishedTotal[]>("/api/v1/markets/published-totals", query),
  infrastructureReadiness: () => get<InfrastructureReadiness>("/api/v1/infrastructure/readiness"),
  infrastructureWarehouses: (query: InfrastructureQuery = {}) => get<InfrastructureWarehouse[]>("/api/v1/infrastructure/warehouses", query),
  infrastructureWarehouse: (id: number) => get<InfrastructureWarehouse>(`/api/v1/infrastructure/warehouses/${encodeURIComponent(id)}`),
  infrastructureWarehouseEvidence: (id: number) => get<InfrastructureWarehouse>(`/api/v1/infrastructure/warehouses/${encodeURIComponent(id)}/evidence`),
  infrastructureColdStorage: (query: InfrastructureQuery = {}) => get<InfrastructureColdStorage[]>("/api/v1/infrastructure/cold-storage", query),
  infrastructureColdStorageRecord: (id: number) => get<InfrastructureColdStorage>(`/api/v1/infrastructure/cold-storage/${encodeURIComponent(id)}`),
  infrastructureColdStorageEvidence: (id: number) => get<InfrastructureColdStorage>(`/api/v1/infrastructure/cold-storage/${encodeURIComponent(id)}/evidence`),
  infrastructureProjects: (query: InfrastructureQuery = {}) => get<InfrastructureProject[]>("/api/v1/infrastructure/projects", query),
  infrastructureProject: (id: number) => get<InfrastructureProject>(`/api/v1/infrastructure/projects/${encodeURIComponent(id)}`),
  infrastructureProjectEvidence: (id: number) => get<InfrastructureProject>(`/api/v1/infrastructure/projects/${encodeURIComponent(id)}/evidence`),
  infrastructureDistricts: () => get<InfrastructureCoverage>("/api/v1/infrastructure/districts"),
  infrastructureCategories: () => get<InfrastructureCoverage>("/api/v1/infrastructure/categories"),
  infrastructureStatistics: () => get<InfrastructureStatistics>("/api/v1/infrastructure/statistics"),
  researchReadiness: () => get<ResearchReadiness>("/api/v1/ai/research/readiness"),
  researchQuery: async (body: { question: string; district?: string; search?: string; review_status?: ReviewStatus; limit?: number }): Promise<ResearchResponse> => {
    const url = new URL("/api/v1/ai/research/query", baseUrl());
    let response: Response;
    try { response = await fetch(url, { method: "POST", cache: "no-store", headers: { ...await operatorHeaders(true), "Content-Type": "application/json" }, body: JSON.stringify(body) }); }
    catch { throw new ApiError(0, "The local research API is unavailable."); }
    if (!response.ok) {
      const payload: unknown = await response.json().catch(() => null);
      const detail = payload && typeof payload === "object" && "detail" in payload ? payload.detail : null;
      throw new ApiError(response.status, typeof detail === "string" && detail.length <= 300 ? detail : `Research query failed (${response.status}).`);
    }
    return await response.json() as ResearchResponse;
  },
  previewDocument: async (body: FormData): Promise<ExtractionPreview> => {
    const url = new URL("/api/v1/extraction/preview", baseUrl());
    let response: Response;
    try { response = await fetch(url, { method: "POST", cache: "no-store", headers: await operatorHeaders(true), body }); }
    catch { throw new ApiError(0, "The local extraction API is unavailable."); }
    if (!response.ok) {
      const payload: unknown = await response.json().catch(() => null);
      const detail = payload && typeof payload === "object" && "detail" in payload ? payload.detail : null;
      throw new ApiError(response.status, typeof detail === "string" && detail.length <= 300 ? detail : `Extraction preview failed (${response.status}).`);
    }
    return await response.json() as ExtractionPreview;
  },
  analyzeEvidence: async (recordId: number, question: string): Promise<AIAnalysisResponse> => {
    const url = new URL("/api/v1/ai/evidence-analysis", baseUrl());
    let response: Response;
    try { response = await fetch(url, { method: "POST", cache: "no-store",
      headers: { ...await operatorHeaders(true), "Content-Type": "application/json" }, body: JSON.stringify({ record_id: recordId, question }) }); }
    catch { throw new ApiError(0, "The local AI service is unavailable."); }
    if (!response.ok) {
      const payload: unknown = await response.json().catch(() => null);
      const detail = payload && typeof payload === "object" && "detail" in payload ? payload.detail : null;
      throw new ApiError(response.status, typeof detail === "string" && detail.length <= 200 ? detail : `AI analysis request failed (${response.status}).`);
    }
    return await response.json() as AIAnalysisResponse;
  },
  downloadReport: async (body: { format: "csv" | "xlsx"; confirmed: true } & ReportQuery): Promise<Response> => {
    const url = new URL("/api/v1/reports/export", baseUrl());
    let response: Response;
    try { response = await fetch(url, { method: "POST", cache: "no-store", headers: { ...await operatorHeaders(true), "Content-Type": "application/json" }, body: JSON.stringify(body) }); }
    catch { throw new ApiError(0, "The local export API is unavailable."); }
    if (!response.ok) {
      const payload: unknown = await response.json().catch(() => null);
      const detail = payload && typeof payload === "object" && "detail" in payload ? payload.detail : null;
      throw new ApiError(response.status, typeof detail === "string" && detail.length <= 200 ? detail : `Export API rejected this request (${response.status}).`);
    }
    return response;
  },
  submitImport: async (body: FormData): Promise<ImportSubmissionResult> => {
    const url = new URL("/api/v1/imports", baseUrl());
    let response: Response;
    try { response = await fetch(url, { method: "POST", cache: "no-store", headers: await operatorHeaders(true), body }); }
    catch { throw new ApiError(0, "The local ingestion API is unavailable."); }
    if (!response.ok) {
      const payload: unknown = await response.json().catch(() => null);
      const detail = payload && typeof payload === "object" && "detail" in payload ? payload.detail : null;
      throw new ApiError(response.status, typeof detail === "string" && detail.length <= 200 ? detail : `Import API rejected this request (${response.status}).`);
    }
    return await response.json() as ImportSubmissionResult;
  },
  submitReview: async (id: number, body: ReviewSubmission): Promise<ReviewResult> => {
    const url = new URL(`/api/v1/records/${encodeURIComponent(id)}/review`, baseUrl());
    let response: Response;
    try {
      response = await fetch(url, { method: "POST", cache: "no-store",
        headers: { ...await operatorHeaders(true), "Content-Type": "application/json" }, body: JSON.stringify(body) });
    } catch {
      throw new ApiError(0, "The local review API is unavailable.");
    }
    if (!response.ok) {
      const payload: unknown = await response.json().catch(() => null);
      const detail = payload && typeof payload === "object" && "detail" in payload ? payload.detail : null;
      const message = typeof detail === "string" && detail.length <= 200
        ? detail : `Review API rejected this decision (${response.status}).`;
      throw new ApiError(response.status, message);
    }
    return await response.json() as ReviewResult;
  },
};
