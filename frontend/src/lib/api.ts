/** Read-only typed boundary for the existing local FastAPI v1 contract. */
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

async function get<T>(path: string, params?: RecordQuery): Promise<T> {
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
};
