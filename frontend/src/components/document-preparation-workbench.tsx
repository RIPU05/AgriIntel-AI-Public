"use client";

import { useState } from "react";
import type { CandidateRecord, CatalogSource, ExtractionPreview, ExtractionReadiness } from "@/lib/api";

function Candidate({ candidate }: { candidate: CandidateRecord }) {
  const [expanded, setExpanded] = useState(false);
  return <article className="candidate-row">
    <div className="candidate-row__main"><div><span className="candidate-id">{candidate.candidate_id} · candidate record</span><h3>{candidate.original_organization_name || "Organization name unresolved"}</h3><p>{candidate.district || "District unresolved"} · {candidate.original_registration_date || "Registration date not reported"}</p></div><button className="candidate-toggle" type="button" aria-expanded={expanded} onClick={() => setExpanded(value => !value)}>{expanded ? "Hide details" : "Inspect"}</button></div>
    <div className="candidate-badges"><span>{candidate.normalized_organization_name ? "Name normalized" : "Name unresolved"}</span><span>{candidate.normalized_registration_date || "Date unresolved"}</span>{candidate.comparisons.length > 0 && <span className="candidate-badge--alert">{candidate.comparisons.length} comparison lead{candidate.comparisons.length === 1 ? "" : "s"}</span>}</div>
    {expanded && <div className="candidate-detail"><dl><div><dt>Original name</dt><dd>{candidate.original_organization_name || "Not reported"}</dd></div><div><dt>Normalized name</dt><dd>{candidate.normalized_organization_name || "Not produced"}</dd></div><div><dt>Evidence</dt><dd>{candidate.evidence_page ? `Page ${candidate.evidence_page}` : "Page unresolved"}{candidate.evidence_row ? ` · row ${candidate.evidence_row}` : ""}</dd></div><div><dt>Source</dt><dd>{candidate.source_title}</dd></div></dl>{candidate.extraction_warnings.length > 0 && <section><h4>Extraction warnings</h4><ul>{candidate.extraction_warnings.map(item => <li key={item}>{item}</li>)}</ul></section>}{candidate.quality_issues.length > 0 && <section><h4>Field-level quality issues</h4><ul>{candidate.quality_issues.map(item => <li key={`${item.field}-${item.code}`}><strong>{item.field}</strong> — {item.message}</li>)}</ul></section>}{candidate.comparisons.length > 0 && <section><h4>Reconciliation leads</h4>{candidate.comparisons.map(match => <div className="comparison-card" key={`${match.existing_record_id}-${match.classification}`}><strong>{match.classification.replaceAll("_", " ")}</strong><p>Existing record {match.existing_record_id}: {match.reason}</p><small>Matching: {match.matching_fields.join(", ") || "none"}. Differing: {match.differing_fields.join(", ") || "none"}.</small><p className="comparison-next">Human step: {match.recommended_review_step}</p></div>)}</section>}</div>}
  </article>;
}

export function DocumentPreparationWorkbench({ catalogue, readiness, unavailable }: { catalogue: CatalogSource[]; readiness: ExtractionReadiness | null; unavailable: boolean }) {
  const [sourceId, setSourceId] = useState(catalogue[0]?.id || "");
  const [file, setFile] = useState<File | null>(null);
  const [result, setResult] = useState<ExtractionPreview | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [pending, setPending] = useState(false);
  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault(); setError(null); setResult(null);
    if (!sourceId || !file) { setError("Choose a registered source and a PDF, CSV or XLSX document."); return; }
    setPending(true);
    try { const body = new FormData(); body.set("source_id", sourceId); body.set("document", file); const response = await fetch("/workspace/sources/prepare/preview", { method: "POST", body }); const payload = await response.json(); if (!response.ok) throw new Error(payload.detail || "Preview failed."); setResult(payload as ExtractionPreview); }
    catch (caught) { setError(caught instanceof Error ? caught.message : "Preview failed."); }
    finally { setPending(false); }
  }
  return <section className="preparation-workbench" aria-labelledby="preparation-heading">
    <div className="preparation-panel"><div className="preparation-panel__top"><span>01 / Validate and inspect</span><strong>{readiness?.enabled ? "Loopback preview available" : "Preview unavailable"}</strong></div><h2 id="preparation-heading">Select the source context first</h2><p>Source identity determines the parser and evidence rules. The uploaded document is processed temporarily and discarded after the response.</p>{unavailable && <p className="preparation-error" role="alert">The local source or extraction API is unavailable. No upload control has been enabled.</p>}
      <form onSubmit={submit}><label className="field"><span>Registered source</span><select value={sourceId} onChange={event => setSourceId(event.target.value)} disabled={!readiness?.enabled || pending}><option value="">Choose a source</option>{catalogue.map(source => <option value={source.id} key={source.id}>{source.title}</option>)}</select></label><label className="field"><span>Document to preview</span><input type="file" accept=".pdf,.csv,.xlsx,application/pdf,text/csv,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" disabled={!readiness?.enabled || pending} onChange={event => setFile(event.target.files?.[0] || null)} /></label><button className="filter-submit" type="submit" disabled={!readiness?.enabled || pending || !sourceId || !file}>{pending ? "Inspecting document…" : "Preview candidates"}</button></form>{readiness && <ul className="preparation-limits">{readiness.limitations.map(item => <li key={item}>{item}</li>)}</ul>}</div>
    {error && <p className="preparation-error" role="alert">{error}</p>}{result && <div className="preparation-result"><header><div><span>02 / Candidate extraction</span><h2>{result.candidate_count} candidate record{result.candidate_count === 1 ? "" : "s"}</h2><p>{result.filename} · {result.format} · {result.persistence.replaceAll("_", " ")}</p></div><span className="candidate-status">Not persisted</span></header><div className="candidate-table" role="list">{result.candidates.map(candidate => <Candidate candidate={candidate} key={candidate.candidate_id} />)}</div><ul className="preparation-limits">{result.limitations.map(item => <li key={item}>{item}</li>)}</ul></div>}
  </section>;
}
