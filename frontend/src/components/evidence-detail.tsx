import Link from "next/link";
import type { ReactNode } from "react";
import { EvidencePanel, StatusIndicator } from "@/components/foundation";
import type { Evidence, VerificationEvent } from "@/lib/api";
import { dateLabel, recordName, reported } from "@/lib/record-presentation";
import { FocusSelectedRecord } from "@/components/workspace-focus";

function storedValue(value: unknown): string {
  if (value === null || value === undefined) return "Missing in stored row";
  if (typeof value === "string" && value.trim() === "") return "Blank in stored row";
  return String(value);
}

export function EvidenceDetail({ evidence, history, historyUnavailable = false, backHref, detailHref, reviewNotice, reviewControls, aiControls }: { evidence: Evidence; history: VerificationEvent[]; historyUnavailable?: boolean; backHref: string; detailHref: string; reviewNotice?: ReactNode; reviewControls?: ReactNode; aiControls?: ReactNode }) {
  const { record, source } = evidence;
  const rawFields = Object.entries(record.raw_values).filter(([key]) => key !== "source_excerpt");
  return <EvidencePanel><div className="evidence-detail">
    <FocusSelectedRecord />
    <Link className="detail-back" href={`${backHref}#record-${record.id}`}>← Back to filtered results</Link>
    <span className="evidence-detail__overline">Historical FPO record · source-backed evidence</span>
    <h3 id="selected-record-heading" tabIndex={-1}>{recordName(record)}</h3>
    <p className="evidence-detail__district">District on record: {reported(record.district)}</p>
    <div className="evidence-detail__status"><StatusIndicator status={record.review_status} />{record.duplicate_flag && <span className="conflict-label">Possible duplicate or conflicting claim — not resolved</span>}</div>
    {record.raw_registration_date && !record.normalized_registration_date && <p className="unresolved-banner">Unresolved registration date: the source prints <strong>{record.raw_registration_date}</strong>, but no normalized date is available. Approval is blocked until reviewed.</p>}
    <p className="evidence-detail__boundary">A historical source listing does not establish current operation. “Extracted” does not mean human verified.</p>
    {reviewNotice}

    <section className="evidence-group" aria-labelledby="source-identity-heading"><h4 id="source-identity-heading">Source identity and locator</h4><dl className="evidence-fields"><div><dt>Title</dt><dd>{source.title}</dd></div><div><dt>Publisher</dt><dd>{source.publisher}</dd></div><div><dt>Locator</dt><dd>PDF page {record.evidence_page}, row {record.evidence_row}</dd></div><div><dt>Source period</dt><dd>{reported(source.reference_period_notes, "Reference period not reported")}</dd></div></dl></section>

    <section className="evidence-group" aria-labelledby="values-heading"><h4 id="values-heading">Original and normalized values</h4><dl className="evidence-fields evidence-fields--values"><div><dt>Original FPO name</dt><dd>{reported(record.raw_fpo_name, "Not reported in source row")}</dd></div><div><dt>Normalized FPO name</dt><dd>{reported(record.normalized_fpo_name, "No normalized name available")}</dd></div><div><dt>Original registration date</dt><dd>{reported(record.raw_registration_date, "Not reported in source row")}</dd></div><div><dt>Normalized registration date</dt><dd>{record.normalized_registration_date ? <time dateTime={record.normalized_registration_date}>{dateLabel(record.normalized_registration_date)}</time> : record.raw_registration_date ? <span className="unresolved-value">Unparsed — no normalized date available</span> : "Not reported in source row"}</dd></div></dl></section>

    <section className="evidence-group" aria-labelledby="excerpt-heading"><h4 id="excerpt-heading">Stored source excerpt</h4>{record.source_excerpt ? <blockquote className="source-excerpt">{record.source_excerpt}</blockquote> : <p>No excerpt is stored for this row. Use the source identity and locator above; do not infer a missing claim.</p>}{rawFields.length > 0 && <details className="raw-fields"><summary>Inspect all stored raw fields</summary><dl className="evidence-fields">{rawFields.map(([key, value]) => <div key={key}><dt>{key.replaceAll("_", " ")}</dt><dd>{storedValue(value)}</dd></div>)}</dl></details>}</section>

    <section className="evidence-group" aria-labelledby="source-provenance-heading"><h4 id="source-provenance-heading">Full source provenance</h4><dl className="evidence-fields"><div><dt>Retrieved</dt><dd><time dateTime={source.retrieval_date}>{dateLabel(source.retrieval_date)}</time></dd></div><div><dt>Published</dt><dd>{source.publication_date ? <time dateTime={source.publication_date}>{dateLabel(source.publication_date)}</time> : "Not reported in source metadata"}</dd></div><div><dt>Original URL</dt><dd><a href={source.original_url} target="_blank" rel="noopener noreferrer">Open original source URL ↗</a> <span className="evidence-hint">External file; availability may change.</span></dd></div><div><dt>PDF SHA-256</dt><dd><code>{source.source_sha256}</code></dd></div></dl><p className="evidence-hint">A row registration date is an event date, not a source list-as-of date or evidence of current operation.</p></section>

    <section className="evidence-group" aria-labelledby="review-notes-heading"><h4 id="review-notes-heading">Conflict and review notes</h4>{record.review_notes.length ? <ul className="review-notes">{record.review_notes.map((note, index) => <li key={`${index}-${note}`}>{note}</li>)}</ul> : <p>No review note is stored for this record.</p>}{record.duplicate_flag && <p className="evidence-hint">A flag identifies a candidate for comparison; it is not a merge or a verdict.</p>}</section>

    <section className="evidence-group" aria-labelledby="history-heading"><h4 id="history-heading">Review history</h4>{historyUnavailable ? <p role="status">Review history could not be loaded. <Link href={detailHref}>Retry this record</Link>.</p> : history.length === 0 ? <p>No human review event is recorded for this claim.</p> : <ol className="review-history">{history.map(event => <li key={event.id}><strong>{event.review_decision.replaceAll("_", " ")}</strong><span>{event.previous_status.replaceAll("_", " ")} → {event.new_status.replaceAll("_", " ")}</span><p>{event.reason}</p><small>Reviewer name (self-reported): {event.reviewer} · Event {event.id} · {event.timestamp}</small></li>)}</ol>}</section>
    {aiControls}
    {reviewControls}
  </div></EvidencePanel>;
}
