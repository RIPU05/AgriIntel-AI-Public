import Link from "next/link";
import { ErrorState, EvidencePanel, ScopeDisclosure, StatusIndicator } from "@/components/foundation";
import { FocusHeading } from "@/components/workspace-focus";
import { ApiError, researchApi, type MarketArrival } from "@/lib/api";

export const metadata = { title: "Market arrival evidence" };

function unitLabel(observation: MarketArrival) {
  if (observation.normalized_unit === "quintal") return `quintals${observation.original_measurement_unit ? ` (${observation.original_measurement_unit})` : ""}`;
  return observation.normalized_unit || observation.original_measurement_unit || "Unit unresolved";
}

function Fingerprint({ value }: { value: string }) {
  return <details className="market-fingerprint"><summary><code>{value.slice(0, 12)}&hellip;{value.slice(-8)}</code></summary><code>{value}</code></details>;
}

export default async function MarketArrivalPage({ params, searchParams }: { params: Promise<{ id: string }>; searchParams: Promise<Record<string, string | string[] | undefined>> }) {
  const { id } = await params;
  const search = await searchParams;
  const returnQuery = new URLSearchParams();
  for (const key of ["district", "commodity", "reference_period", "unit", "statistical_measure", "source_id", "category_level", "review_status", "offset"]) {
    const item = search[key];
    const value = Array.isArray(item) ? item[0] : item;
    if (value) returnQuery.set(key, value);
  }
  const back = `/workspace/markets${returnQuery.toString() ? `?${returnQuery.toString()}` : ""}`;
  const result = await researchApi.marketEvidence(Number(id)).then(value => ({ value })).catch(error => ({ error }));
  if ("error" in result) {
    const unavailable = result.error instanceof ApiError && result.error.status === 0;
    return <main id="main" tabIndex={-1} className="workspace-page content-container market-detail-page"><div className="workspace-intro"><span className="eyebrow"><span className="eyebrow-rule" />Research workspace / market intelligence / evidence</span><h1>Market arrival evidence</h1></div><ErrorState title={unavailable ? "Backend unavailable" : "Observation not found"}>{unavailable ? "The local market API could not be reached. No observation has been substituted." : "This observation is not available in the current database."}</ErrorState><Link className="detail-back" href={back}>&larr; Return to market intelligence</Link></main>;
  }
  const observation = result.value;
  const display = observation.parsed_decimal_value === null ? observation.original_numeric_value ? "Unresolved" : "Not reported" : observation.original_numeric_value ?? observation.parsed_decimal_value;
  return <main id="main" tabIndex={-1} className="workspace-page content-container market-detail-page"><FocusHeading id="market-arrival-heading" /><div className="workspace-intro"><span className="eyebrow"><span className="eyebrow-rule" />Research workspace / market intelligence / evidence</span><h1 id="market-arrival-heading" tabIndex={-1}>Market arrival evidence</h1><p>Source metadata and extracted values are shown together. This is not a source-document preview.</p></div><ScopeDisclosure>Historical annual arrival evidence is not current trading activity, crop production or human verification. No correction is applied here.</ScopeDisclosure><EvidencePanel><article className="market-evidence-detail market-evidence-detail--page"><Link className="detail-back" href={back}>&larr; Return to market observations</Link><span className="evidence-detail__overline">{observation.source_id} · {observation.table_identifier}</span><h2>{observation.original_commodity_label} / {observation.original_district_label}</h2><p className="market-evidence-value"><strong>{display}</strong> <span>{unitLabel(observation)}</span></p><dl className="evidence-fields"><div><dt>Raw value</dt><dd>{observation.original_numeric_value ?? "Not reported"}</dd></div><div><dt>Normalized value</dt><dd>{observation.parsed_decimal_value ?? "Unresolved"}</dd></div><div><dt>Reference period</dt><dd>{observation.reference_period} · annual historical arrival</dd></div><div><dt>District / commodity as printed</dt><dd>{observation.original_district_label} · {observation.original_commodity_label}</dd></div><div><dt>Geographic scope</dt><dd>{observation.geographic_aggregation_level} · {observation.historical_geographic_scope}</dd></div><div><dt>Source unit</dt><dd>{observation.original_measurement_unit || "Unresolved"}</dd></div><div><dt>Physical / printed page</dt><dd>{observation.physical_pdf_page} / {observation.printed_page}</dd></div><div><dt>Table / section</dt><dd><code>{observation.table_identifier}</code><br />{observation.table_title} · {observation.section_title}</dd></div><div><dt>Row / column locator</dt><dd><code>{observation.row_locator}</code><br /><code>{observation.column_locator}</code></dd></div><div><dt>Publisher</dt><dd>{observation.publisher}</dd></div><div><dt>Official source URL</dt><dd><a href={observation.original_url} target="_blank" rel="noreferrer">Open official source ↗</a></dd></div><div><dt>Source fingerprint</dt><dd><Fingerprint value={observation.source_sha256} /></dd></div><div><dt>Review status</dt><dd><StatusIndicator status={observation.review_status} /></dd></div></dl>{observation.extraction_warnings.length > 0 && <div className="market-warning"><strong>Extraction warnings</strong><p>{observation.extraction_warnings.join(" · ")}</p></div>}{observation.quality_issues.length > 0 && <div className="market-warning"><strong>Quality issues</strong><p>{observation.quality_issues.join(" · ")}</p></div>}</article></EvidencePanel></main>;
}
