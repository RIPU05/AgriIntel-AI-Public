import Link from "next/link";
import { EmptyState, ErrorState, ScopeDisclosure } from "@/components/foundation";
import { ApiError, researchApi } from "@/lib/api";
import { dateLabel, reported, sourceFormat } from "@/lib/record-presentation";

export const metadata = { title: "Persisted research sources" };

export default async function SourcesPage() {
  let sources: Awaited<ReturnType<typeof researchApi.sources>> = [];
  let error: string | undefined;
  try { sources = await researchApi.sources(); }
  catch (cause) { error = cause instanceof ApiError && cause.status === 0 ? "Local research API unavailable" : "Could not load persisted sources"; }

  return <main id="main" className="workspace-page content-container sources-page"><div className="workspace-intro"><span className="eyebrow"><span className="eyebrow-rule" />Research workspace / source catalogue</span><h1>Sources</h1><p>Inspect the identity and provenance of source records persisted by the local research API.</p></div><ScopeDisclosure>This API lists persisted sources only. It cannot enumerate registered sources before their first import, and it does not serve a PDF preview or source-specific record count.</ScopeDisclosure>
    {error ? <div className="source-error"><ErrorState title={error}>No source entry has been substituted. Check the loopback FastAPI service and try again.</ErrorState><Link className="retry-link" href="/workspace/sources">Retry sources</Link></div>
      : sources.length === 0 ? <EmptyState title="No persisted source returned">The API returned an empty source catalogue. This does not establish that the local registry has no eligible sources.</EmptyState>
      : <div className="source-list" aria-label="Persisted research sources">{sources.map(source => <article className="source-entry" id={`source-${source.id}`} key={source.id}><header><span>Persisted source · {source.id}</span><h2>{source.title}</h2><p>{source.publisher}</p></header><dl className="evidence-fields"><div><dt>Original format</dt><dd>{sourceFormat(source)}</dd></div><div><dt>Retrieved</dt><dd><time dateTime={source.retrieval_date}>{dateLabel(source.retrieval_date)}</time></dd></div><div><dt>Published</dt><dd>{source.publication_date ? <time dateTime={source.publication_date}>{dateLabel(source.publication_date)}</time> : "Not reported in source metadata"}</dd></div><div><dt>Reference period</dt><dd>{reported(source.reference_period_notes, "Not reported")}</dd></div><div><dt>Original URL</dt><dd><a href={source.original_url} target="_blank" rel="noopener noreferrer">Open original source URL ↗</a> <small>External file; availability may change.</small></dd></div><div><dt>PDF SHA-256</dt><dd><code>{source.source_sha256}</code></dd></div><div><dt>Associated records</dt><dd>Records link to this source by ID. The API does not provide a source-filtered list or per-source total. <Link href="/workspace/explore">Explore all historical records</Link>.</dd></div></dl></article>)}</div>}
  </main>;
}
