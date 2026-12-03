/** Typed server-only boundary for the local FastAPI v1 contract. */
export type ReviewStatus = "extracted" | "needs_review" | "human_verified" | "rejected";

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
  reviewer_identity: "self_reported";
  data_context: "local_research" | "isolated_test_copy";
  actions_by_status: Record<ReviewStatus, ReviewAction[]>;
  transitions: Record<ReviewAction, Partial<Record<ReviewStatus, ReviewStatus>>>;
}

export interface ReviewSubmission {
  action: ReviewAction;
  reviewer: string;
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

async function get<T>(path: string, params?: RecordQuery | ReviewQueueQuery): Promise<T> {
  const url = new URL(path, baseUrl());
  if (params) {
    for (const [key, value] of Object.entries(params)) {
      if (value !== undefined && value !== "") url.searchParams.set(key, String(value));
    }
  }
  let response: Response;
  try {
    response = await fetch(url, { cache: "no-store" });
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
  submitReview: async (id: number, body: ReviewSubmission): Promise<ReviewResult> => {
    const url = new URL(`/api/v1/records/${encodeURIComponent(id)}/review`, baseUrl());
    let response: Response;
    try {
      response = await fetch(url, { method: "POST", cache: "no-store",
        headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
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
