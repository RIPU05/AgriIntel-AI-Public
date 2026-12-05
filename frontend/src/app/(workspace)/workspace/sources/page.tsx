import Link from "next/link";
import { EmptyState, ErrorState, ScopeDisclosure } from "@/components/foundation";
import { SourceImportForm } from "@/components/source-import-form";
import { ApiError, researchApi } from "@/lib/api";
import { dateLabel } from "@/lib/record-presentation";

export const metadata = { title: "Research source catalogue" };

const leads = [
  { name: "SFAC FPO directory under CSS", status: "Listing interface did not yield inspectable rows in the source audit." },
  { name: "AGMARKNET", status: "Interactive market data; district price retrieval was not completed. No adapter." },
  { name: "RajKisan FPO brochure", status: "PDF was reachable, but contents were not inspected as a register. No adapter." },
  { name: "data.gov.in crop resource", status: "Download required a CAPTCHA; no dataset file was obtained. No adapter." },
];

export default async function SourcesPage({ searchParams }: { searchParams: Promise<{ import_run?: string; reused?: string }> }) {
  const params = await searchParams;
  const [catalogueResult, persistedResult, historyResult, researchReadinessResult] = await Promise.allSettled([
    researchApi.sourceCatalogue(), researchApi.sources(), researchApi.importHistory(), researchApi.researchReadiness(),
  ]);
  const catalogue = catalogueResult.status === "fulfilled" ? catalogueResult.value : [];
  const persisted = persistedResult.status === "fulfilled" ? persistedResult.value : [];
  const history = historyResult.status === "fulfilled" ? historyResult.value : [];
  const synthetic = researchReadinessResult.status === "fulfilled" && researchReadinessResult.value.data_context === "synthetic";
  const readinessResult = catalogue.length ? await Promise.allSettled(catalogue.map(source => researchApi.ingestionReadiness(source.id))) : [];
  const readinessById = Object.fromEntries(catalogue.map((source, index) => [source.id, readinessResult[index]?.status === "fulfilled" ? readinessResult[index].value : null]));
  const confirmedRunId = Number(params.import_run);
  const confirmedRun = Number.isSafeInteger(confirmedRunId) && confirmedRunId > 0 ? history.find(run => run.id === confirmedRunId) : undefined;
  return <main id="main" tabIndex={-1} className="workspace-page content-container sources-page"><div className="workspace-intro"><span className="eyebrow"><span className="eyebrow-rule" />Research workspace / provenance</span><h1>Source catalogue</h1><p>See what is registered, what is persisted, and which local import path is actually supported.</p></div>
    <ScopeDisclosure>Registered does not mean imported. The current ingestion registry is FPO-only; source identities for other domains appear in their evidence details when those datasets are available. An audited discovery lead is not an extraction adapter. This is a historical local research prototype, not a live source directory.</ScopeDisclosure>{synthetic && <div className="synthetic-banner" role="status"><strong>SYNTHETIC DEMONSTRATION DATA</strong><span>Persisted source identities in this isolated database are fictional.</span></div>}
    <p className="source-preparation-link"><Link href="/workspace/sources/prepare">Prepare a document for read-only extraction preview →</Link></p>
    {confirmedRun && <p className="source-import-success" role="status">Import run {confirmedRun.id} confirmed by the API{params.reused === "1" ? " (existing identical run reused)" : ""}: {confirmedRun.record_count} processed, {confirmedRun.inserted_count} inserted, {confirmedRun.skipped_count} skipped. Isolated test copy only.</p>}
    <section className="source-section" aria-labelledby="registered-heading"><div className="source-section__head"><span>01 / Registry</span><h2 id="registered-heading">Registered research source</h2><p>Capabilities below come from the backend source registry, not from a successful import.</p></div>
      {catalogueResult.status === "rejected" ? <div className="source-error"><ErrorState title={catalogueResult.reason instanceof ApiError && catalogueResult.reason.status === 0 ? "Local research API unavailable" : "Catalogue unavailable"}>No registered source has been substituted.</ErrorState><Link className="retry-link" href="/workspace/sources">Retry catalogue</Link></div>
      : catalogue.length === 0 ? <EmptyState title="No registered sources returned">No supported adapter can be offered.</EmptyState>
      : <div className="source-list">{catalogue.map(source => {
        const saved = persisted.find(item => item.id === source.id);
        const readiness = readinessById[source.id];
        const runs = history.filter(run => run.source_id === source.id);
        return <article key={source.id} className="source-entry" id={`source-${source.id}`}><header><span>Registered · {persistedResult.status === "rejected" ? "persistence unknown (API unavailable)" : saved ? "persisted in this database" : "not persisted in this database"}</span><h3>{source.title}</h3><p>{source.publisher}</p></header>
          <div className="source-entry__body"><div><dl className="evidence-fields"><div><dt>Research domain</dt><dd>{source.domain} — selected historical rows, not current coverage</dd></div><div><dt>Original format</dt><dd>{source.original_format}</dd></div><div><dt>Implemented import method</dt><dd>Reviewed {source.input_formats.join(" or ")} paired with the fingerprint-matched PDF. The PDF extraction CLI is separate; the upload API does not extract PDF rows automatically.</dd></div><div><dt>District selector</dt><dd>{source.district_parameter_supported ? "Supported" : "Not supported; district comes from each reviewed row"}</dd></div><div><dt>Source period</dt><dd>{source.reference_period_notes}</dd></div><div><dt>Published</dt><dd>{source.publication_date || "Not reported in registry"}</dd></div><div><dt>Original URL</dt><dd><a href={source.original_url} target="_blank" rel="noopener noreferrer">Open registered source ↗</a></dd></div><div><dt>Expected PDF SHA-256</dt><dd><code>{source.expected_pdf_sha256}</code></dd></div><div><dt>Access method</dt><dd>{source.access_method}</dd></div><div><dt>Use and redistribution</dt><dd>Rights are not established here. Keep the PDF local; do not republish it without checking its terms.</dd></div>{saved && <><div><dt>Persisted retrieval date</dt><dd><time dateTime={saved.retrieval_date}>{dateLabel(saved.retrieval_date)}</time></dd></div><div><dt>Persisted fingerprint</dt><dd><code>{saved.source_sha256}</code></dd></div></>}</dl><ul className="source-limitations">{source.limitations.map(limit => <li key={limit}>{limit}</li>)}</ul></div>
          <aside className="source-operation"><h4>Ingestion readiness</h4>{!readiness ? <p>Local ingestion API unavailable. No upload is enabled.</p> : readiness.writes_enabled && readiness.data_context === "isolated_test_copy" ? <p className="source-ready">Available for isolated test-copy import only. Review writes remain separately disabled.</p> : <p>Disabled: {readiness.prerequisites.join("; ") || "isolated test-copy requirement not met"}.</p>}
            {readiness?.writes_enabled && readiness.data_context === "isolated_test_copy" && <SourceImportForm source={source} />}
          </aside></div>
          <section className="source-history" aria-label="Persisted import history"><h4>Import history for this source</h4>{historyResult.status === "rejected" ? <p>Import history unavailable. <Link href="/workspace/sources">Retry</Link>.</p> : runs.length === 0 ? <p>No persisted import run returned for this source.</p> : <div className="source-history__scroll"><table><thead><tr><th scope="col">Run</th><th scope="col">Recorded</th><th scope="col">Processed</th><th scope="col">Inserted</th><th scope="col">Skipped</th><th scope="col">Outcome detail</th></tr></thead><tbody>{runs.map(run => <tr key={run.id}><td>{run.id}</td><td>{run.imported_at}</td><td>{run.record_count}</td><td>{run.inserted_count}</td><td>{run.skipped_count}</td><td>{run.error_information || "No error stored"}</td></tr>)}</tbody></table></div>}<p className="source-history__note">The import model records completion time and counts, but not a separate start time or in-progress state. It does not provide a source-filtered record total.</p></section>
        </article>;
      })}</div>}
    </section>
    <section className="source-section source-leads" aria-labelledby="leads-heading"><div className="source-section__head"><span>02 / Discovery audit</span><h2 id="leads-heading">Not registered for ingestion</h2><p>These are dated source-audit leads, not available import operations.</p></div><ul>{leads.map(lead => <li key={lead.name}><strong>{lead.name}</strong><span>{lead.status}</span></li>)}</ul><p>See the <Link href="/research-scope">research scope</Link> for product limitations. Source audit details remain in the project documentation.</p></section>
  </main>;
}
