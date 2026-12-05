import Link from "next/link";
import { EmptyState, ErrorState, ScopeDisclosure } from "@/components/foundation";
import { ReportDownload } from "@/components/report-download";
import { ApiError, researchApi, type ReportQuery } from "@/lib/api";
import { parseWorkspaceQuery, type RawSearchParams } from "@/lib/workspace-query";

export const metadata = { title: "Historical FPO research reports" };

export default async function ReportsPage({ searchParams }: { searchParams: Promise<RawSearchParams> }) {
  const parsed = parseWorkspaceQuery(await searchParams);
  const query: ReportQuery = { search: parsed.search, district: parsed.district, review_status: parsed.review_status };
  const [summaryResult, readinessResult, districtResult, catalogueResult, importsResult, researchReadinessResult] = await Promise.allSettled([
    researchApi.reportSummary(query), researchApi.exportReadiness(), researchApi.districts(),
    researchApi.sourceCatalogue(), researchApi.importHistory(), researchApi.researchReadiness(),
  ]);
  const summary = summaryResult.status === "fulfilled" ? summaryResult.value : null;
  const readiness = readinessResult.status === "fulfilled" ? readinessResult.value : null;
  const synthetic = researchReadinessResult.status === "fulfilled" && researchReadinessResult.value.data_context === "synthetic";
  const districts = districtResult.status === "fulfilled" ? districtResult.value : [];
  const sources = catalogueResult.status === "fulfilled" ? catalogueResult.value : [];
  const imports = importsResult.status === "fulfilled" ? importsResult.value : [];
  const selected = Boolean(query.search || query.district || query.review_status);
  const failure = summaryResult.status === "rejected" ? summaryResult.reason : null;
  return <main id="main" tabIndex={-1} className="workspace-page content-container reports-page"><div className="workspace-intro"><span className="eyebrow"><span className="eyebrow-rule" />Research workspace / output</span><h1>FPO research reports</h1><p>Describe selected historical FPO rows, then prepare a provenance-preserving local file where export is permitted.</p></div>
    <ScopeDisclosure>This report covers FPO rows only; crop, market and infrastructure observations are not included. Counts are source-backed research <strong>rows</strong>, not confirmed unique organizations or current FPO coverage. Source redistribution rights are unresolved; genuine-data downloads are disabled.</ScopeDisclosure>{synthetic && <div className="synthetic-banner" role="status"><strong>SYNTHETIC DEMONSTRATION DATA</strong><span>Fictional FPO report scope; no genuine export is enabled.</span></div>}
    <form action="/workspace/reports" method="get" className="report-filters" aria-label="Report scope">
      <label className="field">FPO name search<input type="search" name="search" defaultValue={query.search || ""} maxLength={200} placeholder="Normalized FPO name" /></label>
      <label className="field">District<select name="district" defaultValue={query.district || ""}><option value="">All districts</option>{districts.map(district => <option value={district} key={district}>{district}</option>)}{query.district && !districts.includes(query.district) && <option value={query.district}>{query.district}</option>}</select></label>
      <label className="field">Review status<select name="review_status" defaultValue={query.review_status || ""}><option value="">All statuses</option><option value="extracted">Extracted, not verified</option><option value="needs_review">Needs review</option><option value="human_verified">Human verified</option><option value="rejected">Rejected</option></select></label>
      <button type="submit" className="filter-submit">Apply scope</button><Link href="/workspace/reports" className="filter-clear">Clear</Link>
    </form>
    {failure ? <div className="report-error"><ErrorState title={failure instanceof ApiError && failure.status === 0 ? "Local research API unavailable" : "Report summary unavailable"}>No figures have been substituted. Check the loopback API, then retry.</ErrorState><Link href="/workspace/reports" className="retry-link">Retry report</Link></div>
    : summary && <><section className="report-summary" aria-labelledby="report-summary-heading"><div className="report-summary__head"><span>01 / Selected scope</span><h2 id="report-summary-heading">Historical research rows</h2><p>{selected ? "Filtered view" : "All persisted rows"} · {query.district || "all districts"} · {query.review_status?.replaceAll("_", " ") || "all statuses"}{query.search ? ` · name contains “${query.search}”` : ""}</p></div>
      <div className="report-figures"><div><strong>{summary.record_rows}</strong><span>research rows</span></div><div><strong>{summary.possible_duplicate_rows}</strong><span>possible duplicate/conflict rows</span></div><div><strong>{summary.unresolved_registration_dates}</strong><span>unresolved printed dates</span></div><div><strong>{summary.related_import_runs}</strong><span>related completed import runs</span></div></div>
      {summary.record_rows === 0 ? <EmptyState title="No rows match this scope">Change the filters to inspect another subset. No file can be generated from an empty scope.</EmptyState>
      : <div className="report-breakdown"><section><h3>District distribution</h3><dl>{Object.entries(summary.district_counts).map(([name,count]) => <div key={name}><dt>{name}</dt><dd>{count}</dd></div>)}</dl></section><section><h3>Review state</h3><dl>{(["extracted","needs_review","human_verified","rejected"] as const).map(status => <div key={status}><dt>{status === "extracted" ? "Extracted, not verified" : status === "needs_review" ? "Needs review" : status === "human_verified" ? "Human verified" : "Rejected"}</dt><dd>{summary.review_status_counts[status] || 0}</dd></div>)}</dl></section><section><h3>Source distribution</h3><dl>{Object.entries(summary.source_counts).map(([id,count]) => <div key={id}><dt>{sources.find(source => source.id === id)?.title || id}</dt><dd>{count}</dd></div>)}</dl></section></div>}
      <p className="report-boundary">Possible duplicates remain separate research rows. Unique organization totals are not established. The source PDF list-as-of date is unknown.</p></section>
      <ReportDownload query={query} rows={summary.record_rows} readiness={readiness} />
      <section className="report-method" aria-labelledby="report-method-heading"><h2 id="report-method-heading">What the file preserves</h2><p>Record ID, raw and normalized names and dates, district, review status, duplicate flag, source identity, publisher, original URL, page/row locator, retrieval date, reference-period note and source fingerprint. Original PDFs and stored excerpts are excluded.</p><h3>Available import history</h3>{importsResult.status === "rejected" ? <p>Import history is unavailable. <Link href="/workspace/reports">Retry report</Link>.</p> : imports.length === 0 ? <p>No completed import run is stored in this database.</p> : <><p className="report-imports__hint">Scroll the table horizontally to see all import counts.</p><div className="report-imports__scroll" tabIndex={0} role="region" aria-label="Import history table, scroll horizontally"><table><thead><tr><th scope="col">Run</th><th scope="col">Source</th><th scope="col">Recorded at</th><th scope="col">Processed</th><th scope="col">Inserted</th><th scope="col">Skipped</th></tr></thead><tbody>{imports.map(run => <tr key={run.id}><td>{run.id}</td><td>{run.source_id}</td><td>{run.imported_at}</td><td>{run.record_count}</td><td>{run.inserted_count}</td><td>{run.skipped_count}</td></tr>)}</tbody></table></div></>}<p>These are completed runs in this database, not necessarily limited to the selected district or status. The summary count refers to runs linked to selected sources.</p></section></>}
  </main>;
}
