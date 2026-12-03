import type { ReviewStatus } from "@/lib/api";

export const PAGE_SIZE = 50;
export type WorkspaceQuery = { search?: string; district?: string; review_status?: ReviewStatus; offset: number };
export type RawSearchParams = Record<string, string | string[] | undefined>;

function first(value: string | string[] | undefined): string | undefined {
  return Array.isArray(value) ? value[0] : value;
}

export function parseWorkspaceQuery(params: RawSearchParams): WorkspaceQuery {
  const search = first(params.search)?.trim().slice(0, 200) || undefined;
  const district = first(params.district)?.trim().slice(0, 200) || undefined;
  const rawStatus = first(params.review_status);
  const review_status = (["extracted", "needs_review", "human_verified", "rejected"] as const)
    .find(status => status === rawStatus);
  const rawOffset = Number(first(params.offset) ?? "0");
  const offset = Number.isSafeInteger(rawOffset) && rawOffset > 0
    ? Math.floor(rawOffset / PAGE_SIZE) * PAGE_SIZE : 0;
  return { search, district, review_status, offset };
}

export function exploreHref(query: WorkspaceQuery, offset = query.offset): string {
  const params = new URLSearchParams();
  if (query.search) params.set("search", query.search);
  if (query.district) params.set("district", query.district);
  if (query.review_status) params.set("review_status", query.review_status);
  if (offset > 0) params.set("offset", String(offset));
  return `/workspace/explore${params.size ? `?${params}` : ""}`;
}

export function recordHref(id: number, query: WorkspaceQuery): string {
  const context = exploreHref(query).split("?")[1];
  return `/workspace/explore/fpos/${id}${context ? `?${context}` : ""}`;
}
