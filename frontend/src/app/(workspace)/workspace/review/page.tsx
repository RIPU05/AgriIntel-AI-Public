import Link from "next/link";
import { DataTable, EmptyState, ErrorState, ScopeDisclosure, StatusIndicator } from "@/components/foundation";
import { ReviewReadinessPanel } from "@/components/review-readiness";
import { ApiError, researchApi } from "@/lib/api";
import { recordName, reported } from "@/lib/record-presentation";
import { PAGE_SIZE, parseReviewQueueQuery, reviewQueueHref, reviewRecordHref, type RawSearchParams } from "@/lib/workspace-query";

export const metadata = { title: "Human review queue" };

export default async function ReviewPage({ searchParams }: { searchParams: Promise<RawSearchParams> }) {
  const query = parseReviewQueueQuery(await searchParams);
  const [queueResult, readinessResult, districtResult, researchReadinessResult] = await Promise.allSettled([
    researchApi.reviewQueue({ ...query, limit: PAGE_SIZE + 1 }),
    researchApi.reviewReadiness(),
    researchApi.districts(),
    researchApi.researchReadiness(),
  ]);
  const returned = queueResult.status === "fulfilled" ? queueResult.value : [];
  const records = returned.slice(0, PAGE_SIZE);
  const districts = districtResult.status === "fulfilled" ? districtResult.value : [];
  const synthetic = researchReadinessResult.status === "fulfilled" && researchReadinessResult.value.data_context === "synthetic";
  const failure = queueResult.status === "rejected" ? queueResult.reason : null;
  const filtered = Boolean(query.district || query.review_status);
  return <main id="main" tabIndex={-1} className="workspace-page content-container review-page">
    <div className="workspace-intro"><span className="eyebrow"><span className="eyebrow-rule" />Research workspace / decisions</span><h1>Review queue</h1><p>Inspect a source-backed claim before recording any local decision.</p></div>
    <ScopeDisclosure>This queue contains selected historical records awaiting review. Extraction is not human verification; queue size is not a coverage measure.</ScopeDisclosure>
    {synthetic && <div className="synthetic-banner" role="status"><strong>SYNTHETIC DEMONSTRATION DATA</strong><span>Review queue records in this isolated database are fictional.</span></div>}
    <ReviewReadinessPanel readiness={readinessResult.status === "fulfilled" ? readinessResult.value : null} />
    <details className="review-filter-disclosure" open={Boolean(filtered)}><summary>Filter review queue{filtered ? " (active)" : ""}</summary>
      <form className="review-filters" action="/workspace/review" method="get">
        <label className="field">District<select name="district" defaultValue={query.district || ""}><option value="">All districts</option>{districts.map(district => <option value={district} key={district}>{district}</option>)}{query.district && !districts.includes(query.district) && <option value={query.district}>{query.district}</option>}</select></label>
        <label className="field">Review status<select name="review_status" defaultValue={query.review_status || ""}><option value="">All queued statuses</option><option value="extracted">Extracted, not verified</option><option value="needs_review">Needs review</option></select></label>
        <button className="filter-submit" type="submit">Apply filters</button><Link className="filter-clear" href="/workspace/review">Clear filters</Link>
      </form>
    </details>
    <section className="records-panel review-queue" aria-labelledby="review-queue-heading"><div className="panel-bar"><h2 id="review-queue-heading">Source-backed claims</h2></div>
      {failure ? <div className="results-message"><ErrorState title={failure instanceof ApiError && failure.status === 0 ? "Local research API unavailable" : "Review queue unavailable"}>No records have been substituted. Check the local API, then retry.</ErrorState><Link className="retry-link" href={reviewQueueHref(query)}>Retry queue</Link></div>
      : records.length === 0 ? <div className="results-message"><EmptyState title={filtered ? "No queued records match these filters" : "No queued records returned"}>{filtered ? "Try another district or review status. This does not establish that research is complete." : "The local API returned no extracted or needs-review records."}</EmptyState>{filtered && <Link className="retry-link" href="/workspace/review">Clear filters</Link>}</div>
      : <><p className="results-summary" role="status">Showing {records.length} queued {records.length === 1 ? "record" : "records"} on this page{query.offset ? `, after ${query.offset}` : ""}.</p>
        <div className="desktop-records"><DataTable columns={["Producer organization", "District", "Unresolved / reason", "Source locator", "Review status", "Inspect"]}>{records.map(record => <tr key={record.id} className="record-row" id={`record-${record.id}`}><td><Link className="record-name-link" href={reviewRecordHref(record.id, query)}>{recordName(record)}</Link></td><td>{reported(record.district)}</td><td className="queue-issue">{record.raw_registration_date && !record.normalized_registration_date ? <>Date: {record.raw_registration_date}<br /></> : null}{record.duplicate_flag ? <>Possible duplicate or conflict<br /></> : null}{record.review_reason || <span aria-label="No recorded review reason">—</span>}</td><td><span className="record-locator">Page {record.evidence_page}, row {record.evidence_row}</span></td><td><StatusIndicator status={record.review_status} /></td><td><Link className="queue-inspect" href={reviewRecordHref(record.id, query)}>Inspect evidence</Link></td></tr>)}</DataTable></div>
        <div className="mobile-records" aria-label="Review queue records">{records.map(record => <article key={record.id} className="mobile-record" id={`record-${record.id}`}><Link href={reviewRecordHref(record.id, query)}><strong>{recordName(record)}</strong><span>{reported(record.district)} · page {record.evidence_page}, row {record.evidence_row}</span><StatusIndicator status={record.review_status} /><span>{record.raw_registration_date && !record.normalized_registration_date ? `Unresolved date: ${record.raw_registration_date}` : record.duplicate_flag ? "Possible duplicate or conflict" : record.review_reason || "Inspect source and decision history"}</span><b>Inspect evidence →</b></Link></article>)}</div>
        <nav className="record-pagination" aria-label="Review queue pages"><span>Page {Math.floor(query.offset / PAGE_SIZE) + 1}</span>{query.offset > 0 && <Link href={reviewQueueHref(query, Math.max(0, query.offset - PAGE_SIZE))}>Previous</Link>}{returned.length > PAGE_SIZE && <Link href={reviewQueueHref(query, query.offset + PAGE_SIZE)}>Next</Link>}</nav></>}
    </section>
  </main>;
}
