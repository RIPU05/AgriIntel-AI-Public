"use client";

import Link from "next/link";
import { useActionState, useState, type FormEvent } from "react";
import { submitReviewDecision, type ReviewActionState } from "@/app/(workspace)/workspace/review/actions";
import type { Evidence, ReviewAction, ReviewReadiness } from "@/lib/api";
import { recordHref, reviewRecordHref, type ReviewQueueQuery, type WorkspaceQuery } from "@/lib/workspace-query";

const labels: Record<ReviewAction, string> = {
  request_review: "Request review", correct: "Correct normalized value",
  approve: "Human verify", reject: "Reject claim", resolve_duplicate: "Resolve duplicate candidate",
};

export function ReviewDecisionForm({ evidence, readiness, query, reviewContext }: { evidence: Evidence; readiness: ReviewReadiness; query: WorkspaceQuery; reviewContext?: ReviewQueueQuery }) {
  const record = evidence.record;
  const approvalBlocked = record.duplicate_flag || Boolean(record.raw_registration_date && !record.normalized_registration_date);
  const options = (readiness.actions_by_status[record.review_status] || [])
    .filter(action => action !== "resolve_duplicate" || record.duplicate_flag)
    .filter(action => action !== "approve" || !approvalBlocked);
  const [action, setAction] = useState<ReviewAction | "">("");
  const [reviewer, setReviewer] = useState("");
  const [reason, setReason] = useState("");
  const [evidenceChecked, setEvidenceChecked] = useState(false);
  const [name, setName] = useState("");
  const [date, setDate] = useState("");
  const [district, setDistrict] = useState("");
  const [confirmed, setConfirmed] = useState(false);
  const [validationError, setValidationError] = useState<string | null>(null);
  const [state, formAction, pending] = useActionState<ReviewActionState, FormData>(submitReviewDecision, { error: null });
  const detailHref = reviewContext ? reviewRecordHref(record.id, reviewContext) : recordHref(record.id, query);
  const nextStatus = action ? readiness.transitions[action]?.[record.review_status] : undefined;

  function onSubmit(event: FormEvent<HTMLFormElement>) {
    if (confirmed) return;
    event.preventDefault();
    if (!action) { setValidationError("Choose a review action."); return; }
    if (action === "correct" && !name.trim() && !date.trim() && !district.trim()) {
      setValidationError("Enter at least one normalized value to correct."); return;
    }
    setValidationError(null);
    setConfirmed(true);
  }

  return <section className="review-decision" aria-labelledby="review-decision-heading"><div className="review-decision__head"><span>Isolated test copy · local review mode</span><h4 id="review-decision-heading">Record a review decision</h4><p>Reviewer name is self-reported, not authenticated. This decision changes only the isolated migrated test database.</p></div>
    {approvalBlocked && <p className="review-blocked">Human verification is unavailable while a duplicate candidate or printed date remains unresolved. Correct or resolve the issue first; raw source values will not be overwritten.</p>}
    <form action={formAction} onSubmit={onSubmit} onInput={() => setConfirmed(false)} className="review-decision__form">
      <input type="hidden" name="record_id" value={record.id} /><input type="hidden" name="expected_status" value={record.review_status} /><input type="hidden" name="expected_updated_at" value={record.updated_at} />
      <input type="hidden" name="context_search" value={query.search || ""} /><input type="hidden" name="context_district" value={query.district || ""} /><input type="hidden" name="context_status" value={query.review_status || ""} /><input type="hidden" name="context_offset" value={query.offset} /><input type="hidden" name="context_from" value={reviewContext ? "review" : "explore"} />
      <label>Review action<select name="action" value={action} onChange={event => setAction(event.target.value as ReviewAction | "")} required><option value="">Choose an action</option>{options.map(option => <option key={option} value={option}>{labels[option]}</option>)}</select></label>
      {action === "correct" && <fieldset className="review-corrections"><legend>Correct normalized fields only</legend><p>Original source text remains unchanged. A correction leaves the record needing review.</p><label>Normalized FPO name<input name="normalized_fpo_name" value={name} maxLength={500} onChange={event => setName(event.target.value)} /></label><label>Normalized registration date<input name="normalized_registration_date" type="date" value={date} onChange={event => setDate(event.target.value)} /></label><label>Normalized district<input name="district_correction" value={district} maxLength={200} onChange={event => setDistrict(event.target.value)} /></label></fieldset>}
      <label>Reviewer name (self-reported)<input name="reviewer" value={reviewer} onChange={event => setReviewer(event.target.value)} minLength={1} maxLength={200} required autoComplete="name" /></label>
      <label>Reason for this decision<textarea name="reason" value={reason} onChange={event => setReason(event.target.value)} minLength={10} maxLength={2000} rows={3} required placeholder="Explain the evidence and why this decision is appropriate" /></label>
      <label className="review-check"><input type="checkbox" name="evidence_checked" checked={evidenceChecked} onChange={event => setEvidenceChecked(event.target.checked)} required={action === "approve" || action === "resolve_duplicate"} /><span>I inspected the original source evidence above.</span></label>
      {!confirmed ? <button className="review-submit" type="submit">Review proposed decision</button> : <div className="review-confirm" aria-live="polite"><strong>Confirm this test-copy decision</strong><p><b>{labels[action as ReviewAction]}</b> would move this record from <b>{record.review_status.replaceAll("_", " ")}</b> to <b>{nextStatus?.replaceAll("_", " ") || "the backend-determined state"}</b>, subject to backend validation.</p><p>Self-reported reviewer: {reviewer}. Reason: {reason}</p>{action === "correct" && <p>Proposed normalized changes: {name || "name unchanged"}; {date || "date unchanged"}; {district || "district unchanged"}.</p>}<div><button className="review-submit" type="submit" disabled={pending}>{pending ? "Recording decision…" : "Confirm and record"}</button><button className="review-edit" type="button" onClick={() => setConfirmed(false)}>Edit decision</button></div></div>}
      {(validationError || state.error) && <p className="review-error" role="alert">{validationError || state.error} <Link href={detailHref}>Reload evidence</Link></p>}
    </form>
  </section>;
}
