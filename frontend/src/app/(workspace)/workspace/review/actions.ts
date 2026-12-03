"use server";

import { headers } from "next/headers";
import { redirect } from "next/navigation";
import { revalidatePath } from "next/cache";
import { ApiError, researchApi, type ReviewAction, type ReviewStatus, type ReviewSubmission } from "@/lib/api";
import { parseReviewQueueQuery, parseWorkspaceQuery, recordHref, reviewRecordHref } from "@/lib/workspace-query";

export type ReviewActionState = { error: string | null };

function field(data: FormData, name: string): string {
  const value = data.get(name);
  return typeof value === "string" ? value.trim() : "";
}

export async function submitReviewDecision(_previous: ReviewActionState, data: FormData): Promise<ReviewActionState> {
  const requestHeaders = await headers();
  const origin = requestHeaders.get("origin");
  const host = requestHeaders.get("host");
  let originUrl: URL;
  try { originUrl = new URL(origin || ""); }
  catch { return { error: "Review submission origin could not be confirmed." }; }
  if (originUrl.protocol !== "http:" || !["127.0.0.1", "localhost", "[::1]"].includes(originUrl.hostname) || originUrl.host !== host) {
    return { error: "Review decisions require the local, same-origin workspace." };
  }

  const id = Number(field(data, "record_id"));
  const action = field(data, "action") as ReviewAction;
  const reviewer = field(data, "reviewer");
  const reason = field(data, "reason");
  const expectedStatus = field(data, "expected_status") as ReviewStatus;
  const expectedUpdatedAt = field(data, "expected_updated_at");
  const evidenceChecked = field(data, "evidence_checked") === "on";
  const supported = ["request_review", "correct", "approve", "reject", "resolve_duplicate"];
  const statuses = ["extracted", "needs_review", "human_verified", "rejected"];
  if (!Number.isSafeInteger(id) || id < 1 || !supported.includes(action) || !statuses.includes(expectedStatus)
      || !expectedUpdatedAt || Number.isNaN(Date.parse(expectedUpdatedAt))) {
    return { error: "The record or review state is invalid. Reload the evidence and try again." };
  }
  if (reviewer.length < 1 || reviewer.length > 200) return { error: "Enter a self-reported reviewer name (up to 200 characters)." };
  if (reason.length < 10 || reason.length > 2000) return { error: "Enter a meaningful reason of 10–2000 characters." };
  if ((action === "approve" || action === "resolve_duplicate") && !evidenceChecked) return { error: "Confirm that you checked the source evidence before this decision." };

  const corrections: NonNullable<ReviewSubmission["corrections"]> = {};
  if (action === "correct") {
    const name = field(data, "normalized_fpo_name");
    const date = field(data, "normalized_registration_date");
    const district = field(data, "district_correction");
    if (name.length > 500 || district.length > 200) return { error: "A normalized field exceeds its supported length." };
    if (name) corrections.normalized_fpo_name = name;
    if (district) corrections.district = district;
    if (date) {
      if (!/^\d{4}-\d{2}-\d{2}$/.test(date) || Number.isNaN(Date.parse(`${date}T00:00:00Z`))) {
        return { error: "Use a valid ISO registration date (YYYY-MM-DD)." };
      }
      corrections.normalized_registration_date = date;
    }
    if (!Object.keys(corrections).length) return { error: "Provide at least one normalized field to correct." };
  }

  let readiness;
  try { readiness = await researchApi.reviewReadiness(); }
  catch { return { error: "Review readiness is unknown because the local API is unavailable. No decision was submitted." }; }
  if (!readiness.writes_enabled || readiness.data_context !== "isolated_test_copy") {
    return { error: "Review writes are unavailable here. This milestone permits decisions only on the isolated test copy." };
  }
  let current;
  try { current = (await researchApi.evidence(id)).record; }
  catch { return { error: "Current evidence could not be loaded. No decision was submitted." }; }
  if (current.review_status !== expectedStatus || current.updated_at !== expectedUpdatedAt) {
    return { error: "This record changed. Reload evidence before making a decision." };
  }
  if (!readiness.actions_by_status[current.review_status]?.includes(action)) {
    return { error: "That action is not permitted from the current review state." };
  }

  const body: ReviewSubmission = { action, reviewer, reason, evidence_checked: evidenceChecked,
    expected_status: expectedStatus, expected_updated_at: expectedUpdatedAt,
    ...(action === "correct" ? { corrections } : {}) };
  let eventId: number;
  try { eventId = (await researchApi.submitReview(id, body)).event.id; }
  catch (cause) {
    return { error: cause instanceof ApiError ? cause.message : "The review decision could not be recorded." };
  }

  const query = parseWorkspaceQuery({ search: field(data, "context_search"), district: field(data, "context_district"),
    review_status: field(data, "context_status"), offset: field(data, "context_offset") });
  const fromReview = field(data, "context_from") === "review";
  const queueQuery = parseReviewQueueQuery({ district: field(data, "context_district"),
    review_status: field(data, "context_status"), offset: field(data, "context_offset") });
  const url = new URL(fromReview ? reviewRecordHref(id, queueQuery) : recordHref(id, query), "http://127.0.0.1");
  url.searchParams.set("review_event", String(eventId));
  revalidatePath("/workspace/review");
  revalidatePath(`/workspace/explore/fpos/${id}`);
  revalidatePath("/workspace/explore");
  redirect(`${url.pathname}${url.search}`);
}
