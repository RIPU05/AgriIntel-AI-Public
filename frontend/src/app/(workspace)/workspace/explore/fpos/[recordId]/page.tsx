import Link from "next/link";
import { ErrorState, ScopeDisclosure } from "@/components/foundation";
import { EvidenceDetail } from "@/components/evidence-detail";
import { EvidenceAIAnalysis } from "@/components/evidence-ai-analysis";
import { RecordResults } from "@/components/record-results";
import { ReviewDecisionForm } from "@/components/review-decision-form";
import { ReviewReadinessPanel } from "@/components/review-readiness";
import { WorkspaceFilters } from "@/components/workspace-filters";
import { ApiError, researchApi } from "@/lib/api";
import { exploreHref, PAGE_SIZE, parseReviewQueueQuery, parseWorkspaceQuery, recordHref, reviewQueueHref, reviewRecordHref, type RawSearchParams } from "@/lib/workspace-query";

export const metadata = { title: "Historical FPO evidence" };

export default async function RecordEvidencePage({ params, searchParams }: { params: Promise<{ recordId: string }>; searchParams: Promise<RawSearchParams> }) {
  const [{ recordId }, rawQuery] = await Promise.all([params, searchParams]);
  const query = parseWorkspaceQuery(rawQuery);
  const fromReview = rawQuery.from === "review";
  const reviewContext = fromReview ? parseReviewQueueQuery(rawQuery) : undefined;
  const id = Number(recordId);
  const backHref = reviewContext ? reviewQueueHref(reviewContext) : exploreHref(query);
  if (!Number.isSafeInteger(id) || id < 1) return <main id="main" tabIndex={-1} className="workspace-page content-container"><ErrorState title="Invalid record link">The record ID is not valid. No evidence was requested.</ErrorState><Link className="retry-link" href={backHref}>Back to results</Link></main>;

  const [evidenceResult, historyResult, recordResult, districtResult, readinessResult, aiReadinessResult, researchReadinessResult] = await Promise.allSettled([
    researchApi.evidence(id),
    researchApi.history(id),
    researchApi.records({ ...query, limit: PAGE_SIZE + 1 }),
    researchApi.districts(),
    researchApi.reviewReadiness(),
    researchApi.aiReadiness(),
    researchApi.researchReadiness(),
  ]);
  const returned = recordResult.status === "fulfilled" ? recordResult.value : [];
  const records = returned.slice(0, PAGE_SIZE);
  const districts = districtResult.status === "fulfilled" ? districtResult.value : [];
  const listFailure = recordResult.status === "rejected" ? recordResult.reason : undefined;
  const listError = listFailure instanceof ApiError && listFailure.status === 0 ? "Local research API unavailable" : listFailure ? "Could not load historical records" : undefined;
  const detailHref = reviewContext ? reviewRecordHref(id, reviewContext) : recordHref(id, query);
  const readiness = readinessResult.status === "fulfilled" ? readinessResult.value : null;
  const aiReadiness = aiReadinessResult.status === "fulfilled" ? aiReadinessResult.value : null;
  const synthetic = researchReadinessResult.status === "fulfilled" && researchReadinessResult.value.data_context === "synthetic";
  const eventId = Number(rawQuery.review_event);
  const confirmedEvent = Number.isSafeInteger(eventId) && eventId > 0 && historyResult.status === "fulfilled"
    ? historyResult.value.find(event => event.id === eventId && event.record_id === id) : undefined;
  const reviewNotice = <><ReviewReadinessPanel readiness={readiness} />{confirmedEvent && <p className="review-success" role="status">Decision recorded in the isolated test copy as audit event {confirmedEvent.id}: {confirmedEvent.review_decision.replaceAll("_", " ")}. This is not verification of the genuine research database.</p>}</>;
  const reviewControls = readiness?.writes_enabled && readiness.data_context === "isolated_test_copy" && historyResult.status === "fulfilled" && evidenceResult.status === "fulfilled"
    ? <ReviewDecisionForm evidence={evidenceResult.value} readiness={readiness} query={query} reviewContext={reviewContext} /> : null;

  return <main id="main" tabIndex={-1} className={`workspace-page content-container live-explore detail-page${fromReview ? " detail-page--review" : ""}`}><div className="workspace-intro detail-intro"><span className="eyebrow"><span className="eyebrow-rule" />Research workspace / source-backed record</span><h1>FPO records <em>(historical)</em></h1><p>Inspect original evidence and recorded decisions. Review writes are available only against an explicitly enabled isolated test copy.</p></div><div className="detail-scope"><ScopeDisclosure>A historical listing does not establish current operation. An extracted value is not a human-verified finding.</ScopeDisclosure></div>{synthetic && <div className="synthetic-banner" role="status"><strong>SYNTHETIC DEMONSTRATION DATA</strong><span>Fictional FPO evidence in an isolated test database.</span></div>}
    <div className="detail-filters"><WorkspaceFilters query={query} districts={districts} districtsUnavailable={districtResult.status === "rejected"} /></div>
    <div className="workspace-panels workspace-panels--live workspace-panels--detail"><div className="detail-results"><RecordResults records={records} query={query} hasMore={returned.length > PAGE_SIZE} selectedId={id} error={listError} /></div><div className="detail-inspector">{evidenceResult.status === "fulfilled" ? <EvidenceDetail evidence={evidenceResult.value} history={historyResult.status === "fulfilled" ? historyResult.value : []} historyUnavailable={historyResult.status === "rejected"} backHref={backHref} detailHref={detailHref} reviewNotice={reviewNotice} reviewControls={reviewControls} aiControls={<EvidenceAIAnalysis recordId={id} readiness={aiReadiness} />} /> : <div className="evidence-error"><ErrorState title={evidenceResult.reason instanceof ApiError && evidenceResult.reason.status === 404 ? "Record not found" : evidenceResult.reason instanceof ApiError && evidenceResult.reason.status === 0 ? "Local research API unavailable" : "Evidence could not be loaded"}>No evidence has been substituted. Check the record link or local API and retry.</ErrorState><div className="research-link-row"><Link className="retry-link" href={detailHref}>Retry evidence</Link><Link className="retry-link" href={backHref}>Back to results</Link></div></div>}</div></div>
  </main>;
}
