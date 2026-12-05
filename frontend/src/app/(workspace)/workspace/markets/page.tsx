import Link from "next/link";
import { EmptyState, ErrorState, EvidencePanel, ScopeDisclosure } from "@/components/foundation";
import { FocusHeading, FocusReturnedRecord } from "@/components/workspace-focus";
import { researchApi, type MarketArrival, type MarketReadiness, type MarketStatistics } from "@/lib/api";

export const metadata = { title: "Market Intelligence" };
const PAGE_SIZE = 12;
type RawParams = Record<string, string | string[] | undefined>;

function value(params: RawParams, key: string) {
  const item = params[key];
  return Array.isArray(item) ? item[0] || "" : item || "";
}

function queryFrom(params: RawParams) {
  return {
    district: value(params, "district"), commodity: value(params, "commodity"), reference_period: value(params, "reference_period"),
    unit: value(params, "unit"), statistical_measure: value(params, "statistical_measure"), source_id: value(params, "source_id"),
    category_level: value(params, "category_level") || "all", review_status: value(params, "review_status"),
    offset: Number(value(params, "offset") || "0"), selected: value(params, "selected"),
  };
}

function hrefFor(query: ReturnType<typeof queryFrom>, changes: Record<string, string | number | undefined>) {
  const params = new URLSearchParams();
  const merged = { ...query, ...changes };
  for (const [key, item] of Object.entries(merged)) {
    if (key !== "selected" && item !== undefined && item !== "" && item !== 0) params.set(key, String(item));
  }
  if (merged.selected) params.set("selected", String(merged.selected));
  const encoded = params.toString();
  return `/workspace/markets${encoded ? `?${encoded}` : ""}`;
}

function detailHrefFor(query: ReturnType<typeof queryFrom>, id: number) {
  const listing = hrefFor(query, { selected: undefined });
  const suffix = listing.includes("?") ? listing.slice(listing.indexOf("?")) : "";
  return `/workspace/markets/arrivals/${id}${suffix}`;
}

function valueLabel(observation: MarketArrival) {
  if (observation.parsed_decimal_value === null) return observation.original_numeric_value ? "Unresolved" : "Not reported";
  return observation.original_numeric_value ?? observation.parsed_decimal_value;
}

function unitLabel(observation: MarketArrival) {
  if (observation.normalized_unit === "quintal") return `quintals${observation.original_measurement_unit ? ` (${observation.original_measurement_unit})` : ""}`;
  return observation.normalized_unit || observation.original_measurement_unit || "Unit unresolved";
}

function statusLabel(status: MarketArrival["review_status"]) {
  return status === "extracted" ? "Extracted · not verified" : status.replaceAll("_", " ");
}

function Status({ status }: { status: MarketArrival["review_status"] }) {
  return <span className={`market-status market-status--${status}`}><span aria-hidden="true" />{statusLabel(status)}</span>;
}

function Fingerprint({ value }: { value: string }) {
  return <details className="market-fingerprint"><summary><code>{value.slice(0, 12)}&hellip;{value.slice(-8)}</code></summary><code>{value}</code></details>;
}

function readinessLabel(readiness: MarketReadiness) {
  const labels: Record<MarketReadiness["state"], string> = {
    market_schema_not_installed: "Market dataset not yet available", empty: "Market dataset not yet available",
    synthetic_test_dataset: "Synthetic demonstration dataset", authorized_genuine_dataset: "Authorized genuine dataset",
    restricted_dataset_access: "Market dataset not yet available", incompatible_schema: "Market dataset not yet available", database_unavailable: "Backend unavailable",
  };
  return labels[readiness.state];
}

function ReadinessBlock({ readiness }: { readiness: MarketReadiness }) {
  const synthetic = readiness.state === "synthetic_test_dataset";
  return <div className={`market-readiness market-readiness--${readiness.state}`}><span className="market-readiness__cue" aria-hidden="true" /><div><strong>{readinessLabel(readiness)}</strong><p>{synthetic ? `${readiness.observation_count} fictional observations are isolated for interface testing.` : readiness.prerequisites[0] || "An authorized market dataset is not available for research in the current database."}</p></div></div>;
}

function ObservationTable({ rows, query }: { rows: MarketArrival[]; query: ReturnType<typeof queryFrom> }) {
  return <div className="market-results-table-wrap" role="region" aria-label="Market arrivals, scroll horizontally when needed" tabIndex={0}><table className="data-table market-results-table"><caption className="sr-only">Historical market arrival observations</caption><thead><tr><th scope="col">District</th><th scope="col">Commodity</th><th scope="col">Period</th><th scope="col">Arrivals</th><th scope="col">Status</th><th scope="col">Evidence</th></tr></thead><tbody>{rows.map(row => <tr key={row.id} className={String(row.id) === query.selected ? "market-row market-row--selected" : "market-row"}><td><Link href={hrefFor(query, { selected: row.id })} className="market-observation-link">{row.original_district_label}</Link><small>{row.commodity_aggregation_level === "published_total" ? "Published category total" : "District observation"}</small></td><td><strong>{row.original_commodity_label}</strong><small>{row.commodity_aggregation_level === "published_total" ? "Combined category" : "Individual commodity"}</small></td><td>{row.reference_period}<small>{row.statistical_measure}</small></td><td className="market-number">{valueLabel(row)}<small>{unitLabel(row)}</small></td><td><Status status={row.review_status} /></td><td><Link href={detailHrefFor(query, row.id)} className="market-locator">p. {row.physical_pdf_page} / print {row.printed_page}<small>{row.column_locator}</small></Link></td></tr>)}</tbody></table><div className="market-mobile-observations" aria-label="Historical market arrival observation list">{rows.map(row => <article className={`market-mobile-observation${String(row.id) === query.selected ? " market-mobile-observation--selected" : ""}`} key={row.id}><div className="market-mobile-observation__top"><Link href={detailHrefFor(query, row.id)} className="market-observation-link">{row.original_district_label}</Link><Status status={row.review_status} /></div><p><strong>{row.original_commodity_label}</strong><span>{row.reference_period} · {row.statistical_measure}</span></p><dl><div><dt>Arrivals</dt><dd>{valueLabel(row)} <small>{unitLabel(row)}</small></dd></div><div><dt>Evidence</dt><dd>p. {row.physical_pdf_page} / {row.printed_page}</dd></div></dl><Link href={detailHrefFor(query, row.id)} className="market-mobile-observation__evidence">Open evidence · {row.column_locator}</Link></article>)}</div></div>;
}

function Inspector({ observation, query }: { observation: MarketArrival | null; query: ReturnType<typeof queryFrom> }) {
  if (!observation) return <EvidencePanel><EmptyState title="Select an observation">Open a district observation to inspect the original value, normalized value and source locator. No source-document preview is available.</EmptyState></EvidencePanel>;
  return <EvidencePanel><FocusHeading id="selected-market-observation-heading" /><article className="market-evidence-detail"><Link className="detail-back" href={hrefFor(query, { selected: undefined })}>&larr; Back to observations</Link><span className="evidence-detail__overline">{observation.source_id} · {observation.table_identifier}</span><h3 tabIndex={-1} id="selected-market-observation-heading">{observation.original_commodity_label} / {observation.original_district_label}</h3><p className="market-evidence-value"><strong>{valueLabel(observation)}</strong> <span>{unitLabel(observation)}</span></p><dl className="evidence-fields"><div><dt>Raw value</dt><dd>{observation.original_numeric_value ?? "Not reported"}</dd></div><div><dt>Normalized value</dt><dd>{observation.parsed_decimal_value ?? "Unresolved"}</dd></div><div><dt>Reference period</dt><dd>{observation.reference_period} · historical annual arrival</dd></div><div><dt>Labels as printed</dt><dd>{observation.original_district_label} · {observation.original_commodity_label}</dd></div><div><dt>Source pages</dt><dd>Physical {observation.physical_pdf_page} · printed {observation.printed_page}</dd></div><div><dt>Table / section</dt><dd><code>{observation.table_identifier}</code><br />{observation.table_title} · {observation.section_title}</dd></div><div><dt>Row / column</dt><dd><code>{observation.row_locator}</code><br /><code>{observation.column_locator}</code></dd></div><div><dt>Publisher</dt><dd>{observation.publisher}</dd></div><div><dt>Official source</dt><dd><a href={observation.original_url} target="_blank" rel="noreferrer">Open official source ↗</a></dd></div><div><dt>Fingerprint</dt><dd><Fingerprint value={observation.source_sha256} /></dd></div><div><dt>Review status</dt><dd><Status status={observation.review_status} /></dd></div></dl>{observation.extraction_warnings.length > 0 && <div className="market-warning"><strong>Extraction warnings</strong><p>{observation.extraction_warnings.join(" · ")}</p></div>}{observation.quality_issues.length > 0 && <div className="market-warning"><strong>Quality issues</strong><p>{observation.quality_issues.join(" · ")}</p></div>}<Link className="market-detail-link" href={detailHrefFor(query, observation.id)}>Open full evidence view →</Link></article></EvidencePanel>;
}

function ComparisonSection({ statistics }: { statistics: MarketStatistics | null }) {
  const comparisons = statistics?.published_total_comparisons || [];
  const limitations = statistics?.limitations.filter(item => item.toLowerCase().includes("conflict")) || [];
  if (!statistics || (!comparisons.length && !limitations.length)) return null;
  return <section className="market-comparison" aria-labelledby="market-comparison-heading"><div className="market-section-head"><span>04 / Compatible comparison</span><h2 id="market-comparison-heading">District sum and published total</h2><p>Backend comparison only: matching period, unit, measure and commodity scope. Individual commodities are never added to the published TOTAL category.</p></div>{limitations.length > 0 && <div className="market-warning"><strong>Comparison withheld</strong><p>{limitations.join(" ")}</p></div>}{comparisons.length > 0 && <div className="market-comparison-table-wrap" role="region" aria-label="Market comparisons, scroll horizontally when needed" tabIndex={0}><table><caption className="sr-only">Compatible district and published total comparisons</caption><thead><tr><th scope="col">Commodity</th><th scope="col">District rows</th><th scope="col">District sum</th><th scope="col">Published total</th><th scope="col">Result</th></tr></thead><tbody>{comparisons.map(item => <tr key={`${item.commodity}-${item.reference_period}`}><td>{item.commodity}</td><td>{item.district_count}</td><td className="market-number">{item.district_sum}</td><td className="market-number">{item.published_total}</td><td>{item.status}</td></tr>)}</tbody></table></div>}</section>;
}

export default async function MarketsPage({ searchParams }: { searchParams: Promise<RawParams> }) {
  const query = queryFrom(await searchParams);
  const readinessResult = await Promise.allSettled([researchApi.marketReadiness()]);
  const readiness = readinessResult[0].status === "fulfilled" ? readinessResult[0].value : null;
  if (!readiness) return <main id="main" tabIndex={-1} className="workspace-page content-container markets-page"><div className="workspace-intro"><span className="eyebrow"><span className="eyebrow-rule" />Research workspace / market intelligence</span><h1>Market intelligence</h1><p>Historical market-arrival research with source boundaries kept visible.</p></div><ErrorState title="Backend unavailable">The market readiness service could not be reached. No market observations have been substituted.</ErrorState></main>;
  const available = readiness.state === "synthetic_test_dataset" || readiness.state === "authorized_genuine_dataset";
  const results = available ? await Promise.allSettled([
    researchApi.marketArrivals({ district: query.district, commodity: query.commodity, reference_period: query.reference_period, unit: query.unit, statistical_measure: query.statistical_measure, source_id: query.source_id, category_level: query.category_level as "individual" | "combined" | "all", review_status: query.review_status as MarketArrival["review_status"], limit: PAGE_SIZE + 1, offset: query.offset }),
    researchApi.marketDistricts(), researchApi.marketCommodities(), query.selected ? researchApi.marketEvidence(Number(query.selected)) : Promise.resolve(null),
    researchApi.marketStatistics({ district: query.district, commodity: query.commodity, reference_period: query.reference_period, unit: query.unit, statistical_measure: query.statistical_measure, source_id: query.source_id, category_level: query.category_level as "individual" | "combined" | "all", review_status: query.review_status as MarketArrival["review_status"] }),
  ]) : [];
  const rowsResult = results[0];
  const rowsResponse = rowsResult?.status === "fulfilled" ? rowsResult.value : [];
  const rows = rowsResponse.slice(0, PAGE_SIZE);
  const hasMore = rowsResponse.length > PAGE_SIZE;
  const districts = results[1]?.status === "fulfilled" ? results[1].value.values : [];
  const commodities = results[2]?.status === "fulfilled" ? results[2].value.values : [];
  const selected = results[3]?.status === "fulfilled" ? results[3].value : null;
  const statistics = results[4]?.status === "fulfilled" ? results[4].value : null;
  const apiFailure = rowsResult?.status === "rejected";
  const synthetic = readiness.state === "synthetic_test_dataset";
  const previous = query.offset > 0 ? hrefFor(query, { offset: Math.max(0, query.offset - PAGE_SIZE), selected: undefined }) : null;
  const next = hasMore ? hrefFor(query, { offset: query.offset + PAGE_SIZE, selected: undefined }) : null;
  const sourceLabel = rows[0]?.source_title || "Rajasthan Agricultural Statistics 2022–23";
  return <main id="main" tabIndex={-1} className="workspace-page content-container markets-page"><FocusReturnedRecord /><div className="workspace-intro"><span className="eyebrow"><span className="eyebrow-rule" />Research workspace / market intelligence</span><h1>Market intelligence</h1><p>Inspect annual district-level market arrivals while keeping the source, period, unit and review boundary in view.</p></div><ScopeDisclosure>These are historical annual arrivals in quintals, not daily mandi prices or current trading activity. They are not crop production or farm-harvest measurements.</ScopeDisclosure>{synthetic ? <div className="synthetic-banner" role="status"><strong>SYNTHETIC DEMONSTRATION DATA</strong><span>{readiness.observation_count} fictional observations in an isolated test database. Not genuine agricultural research.</span></div> : <ReadinessBlock readiness={readiness} />}{available ? <><section className="market-scope" aria-labelledby="market-scope-heading"><div className="market-section-head"><span>01 / Research scope</span><h2 id="market-scope-heading">Historical market arrivals</h2><p>{sourceLabel}. Source preparation is distinct from persistence and human verification.</p></div><dl className="market-scope-grid"><div><dt>Reference period</dt><dd>{query.reference_period || "2022–23"}</dd></div><div><dt>Measure</dt><dd>{query.statistical_measure || "Market arrivals"}</dd></div><div><dt>Geography</dt><dd>{query.district || "33 historical districts"}</dd></div><div><dt>Unit</dt><dd>{query.unit || "Quintals"}</dd></div></dl></section><form className="market-filters" action="/workspace/markets" method="get" aria-label="Market research filters"><label className="field"><span>District</span><select name="district" defaultValue={query.district}><option value="">All districts</option>{districts.map(item => <option value={item} key={item}>{item}</option>)}</select></label><label className="field"><span>Commodity / category</span><select name="commodity" defaultValue={query.commodity}><option value="">All commodities</option>{commodities.map(item => <option value={item} key={item}>{item === "total" ? "TOTAL · combined category" : item}</option>)}</select></label><label className="field"><span>Reference period</span><input name="reference_period" defaultValue={query.reference_period} placeholder="e.g. 2022-23" maxLength={50} /></label><label className="field"><span>Unit</span><input name="unit" defaultValue={query.unit} placeholder="e.g. quintal" maxLength={50} /></label><label className="field"><span>Category handling</span><select name="category_level" defaultValue={query.category_level}><option value="all">Individual + TOTAL</option><option value="individual">Individual only</option><option value="combined">TOTAL only</option></select></label><label className="field"><span>Review status</span><select name="review_status" defaultValue={query.review_status}><option value="">All statuses</option><option value="extracted">Extracted</option><option value="needs_review">Needs review</option><option value="human_verified">Human verified</option><option value="rejected">Rejected</option></select></label><button className="filter-submit" type="submit">Apply filters</button><Link className="filter-clear" href="/workspace/markets">Clear all</Link></form><div className={`market-workspace-panels${apiFailure ? " market-workspace-panels--error" : ""}`}><section className="market-results-panel" aria-labelledby="market-results-heading"><div className="panel-bar"><h2 id="market-results-heading">Observations <span>/{rows.length} shown</span></h2></div>{apiFailure ? <ErrorState title="Observations unavailable">The market API did not return a result. No local or synthetic fallback has been used.</ErrorState> : rows.length === 0 ? <EmptyState title="No observations match this scope">Clear or adjust the filters. Empty results are not evidence of zero arrivals.</EmptyState> : <><ObservationTable rows={rows} query={query} /><div className="market-pagination">{previous ? <Link href={previous}>&larr; Previous</Link> : <span>First page</span>}<span>Rows {query.offset + 1}&ndash;{query.offset + rows.length}{hasMore ? " +" : ""}</span>{next ? <Link href={next}>Next &rarr;</Link> : <span>End of results</span>}</div></>}</section><Inspector observation={selected} query={query} /></div><ComparisonSection statistics={statistics} /></> : <section className="market-unavailable"><EmptyState title="Market dataset not yet available">The source has been prepared, but an authorized market dataset is not available for research in the current database. Prepared candidate cells and synthetic observations are not being substituted.</EmptyState></section>}</main>;
}
