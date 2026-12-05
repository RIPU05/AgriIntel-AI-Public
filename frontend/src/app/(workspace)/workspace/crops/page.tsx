import Link from "next/link";
import { EmptyState, ErrorState, EvidencePanel, ScopeDisclosure } from "@/components/foundation";
import { FocusHeading, FocusReturnedRecord } from "@/components/workspace-focus";
import { researchApi, type CropObservation, type CropReadiness } from "@/lib/api";

export const metadata = { title: "Crop Intelligence" };
const PAGE_SIZE = 12;
type RawParams = Record<string, string | string[] | undefined>;

function value(params: RawParams, key: string) {
  const item = params[key];
  return Array.isArray(item) ? item[0] || "" : item || "";
}

function queryFrom(params: RawParams) {
  return {
    district: value(params, "district"), crop: value(params, "crop"), reference_period: value(params, "reference_period"),
    season: value(params, "season"), statistical_measure: value(params, "statistical_measure"), unit: value(params, "unit"),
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
  return `/workspace/crops${encoded ? `?${encoded}` : ""}`;
}

function detailHrefFor(query: ReturnType<typeof queryFrom>, id: number) {
  const listing = hrefFor(query, { selected: undefined });
  const suffix = listing.includes("?") ? listing.slice(listing.indexOf("?")) : "";
  return `/workspace/crops/observations/${id}${suffix}`;
}

function valueLabel(observation: CropObservation) {
  if (observation.parsed_numeric_value === null) return "Unresolved";
  return observation.original_numeric_value ?? observation.parsed_numeric_value;
}

function unitLabel(observation: CropObservation) {
  if (observation.normalized_unit === "metric_tonne") return `metric tonnes${observation.original_unit ? ` (${observation.original_unit})` : ""}`;
  return observation.normalized_unit || observation.original_unit || "Unit unresolved";
}

function Fingerprint({ value }: { value: string }) {
  return <details className="crop-fingerprint"><summary><code>{value.slice(0, 12)}&hellip;{value.slice(-8)}</code></summary><code>{value}</code></details>;
}

function readinessLabel(readiness: CropReadiness) {
  const labels: Record<CropReadiness["state"], string> = {
    crop_schema_not_installed: "Crop schema unavailable", empty: "Crop dataset is empty", synthetic_test_dataset: "Synthetic demonstration dataset",
    authorized_genuine_dataset: "Authorized genuine dataset", restricted_dataset_access: "Restricted data access",
    incompatible_schema: "Incompatible crop schema", database_unavailable: "Backend unavailable",
  };
  return labels[readiness.state];
}

function ReadinessBlock({ readiness }: { readiness: CropReadiness }) {
  const synthetic = readiness.state === "synthetic_test_dataset";
  return <div className={`crop-readiness crop-readiness--${readiness.state}`}><span className="crop-readiness__cue" aria-hidden="true" /><div><strong>{readinessLabel(readiness)}</strong><p>{synthetic ? `${readiness.observation_count} fictional observations are isolated for interface testing.` : readiness.prerequisites[0] || "No crop observations are available in this database."}</p></div></div>;
}

function ObservationTable({ rows, query }: { rows: CropObservation[]; query: ReturnType<typeof queryFrom> }) {
  return <div className="crop-results-table-wrap" role="region" aria-label="Crop observations, scroll horizontally when needed" tabIndex={0}><table className="data-table crop-results-table"><caption className="sr-only">Crop production observations</caption><thead><tr><th scope="col">District</th><th scope="col">Crop / category</th><th scope="col">Period</th><th scope="col">Production</th><th scope="col">Status</th><th scope="col">Evidence</th></tr></thead><tbody>{rows.map(row => <tr key={row.id} className={String(row.id) === query.selected ? "crop-row crop-row--selected" : "crop-row"}><td><Link href={hrefFor(query, { selected: row.id })} className="crop-observation-link">{row.original_district_name}</Link><small>{row.row_type === "state_total" ? "Published state total" : "District observation"}</small></td><td><strong>{row.original_crop_name}</strong><small>{row.normalized_crop_name === "total" ? "Combined category" : "Individual crop"}</small></td><td>{row.reference_period}<small>{row.season}</small></td><td className="crop-number">{valueLabel(row)}<small>{unitLabel(row)}</small></td><td><span className={`crop-status crop-status--${row.review_status}`}><span aria-hidden="true" />{row.review_status === "extracted" ? "Extracted" : row.review_status.replaceAll("_", " ")}</span></td><td><Link href={hrefFor(query, { selected: row.id })} className="crop-locator">p. {row.physical_pdf_page}{row.printed_page ? ` / print ${row.printed_page}` : ""}<small>{row.column_locator}</small></Link></td></tr>)}</tbody></table><div className="crop-mobile-observations" aria-label="Crop production observation list">{rows.map(row => <article className={`crop-mobile-observation${String(row.id) === query.selected ? " crop-mobile-observation--selected" : ""}`} key={row.id}><div className="crop-mobile-observation__top"><Link href={detailHrefFor(query, row.id)} className="crop-observation-link">{row.original_district_name}</Link><span className={`crop-status crop-status--${row.review_status}`}><span aria-hidden="true" />{row.review_status === "extracted" ? "Extracted" : row.review_status.replaceAll("_", " ")}</span></div><p><strong>{row.original_crop_name}</strong><span>{row.normalized_crop_name === "total" ? "Combined category" : "Individual crop"}</span></p><dl><div><dt>Period</dt><dd>{row.reference_period} &middot; {row.season}</dd></div><div><dt>Production</dt><dd>{valueLabel(row)} <small>{unitLabel(row)}</small></dd></div></dl><Link href={detailHrefFor(query, row.id)} className="crop-mobile-observation__evidence">Evidence &middot; p. {row.physical_pdf_page} / {row.column_locator} </Link></article>)}</div></div>;
}

function ComparisonStrip({ rows }: { rows: CropObservation[] }) {
  const eligible = rows.filter(row => row.row_type === "district" && row.normalized_crop_name !== "total" && row.parsed_numeric_value !== null);
  if (eligible.length < 2) return null;
  const comparisonScopes = new Set(eligible.map(row => `${row.normalized_crop_name}|${row.reference_period}|${row.season}|${row.statistical_measure}|${row.normalized_unit || row.original_unit || ""}`));
  if (comparisonScopes.size !== 1) return null;
  const numeric = eligible.map(row => Number(row.parsed_numeric_value));
  const max = Math.max(...numeric, 0);
  if (!Number.isFinite(max) || max <= 0) return null;
  return <section className="crop-comparison" aria-labelledby="crop-comparison-heading"><div className="crop-section-head"><span>04 / Compatible comparison</span><h2 id="crop-comparison-heading">District production</h2><p>Same crop, period, season and unit as the selected observations. This is a visual comparison, not a productivity or yield claim.</p></div><div className="crop-bars">{eligible.map((row, index) => <div className="crop-bar" key={row.id}><span>{row.normalized_district_name}</span><div className="crop-bar__track"><span style={{ width: `${Math.max(2, numeric[index] / max * 100)}%` }} /></div><strong>{valueLabel(row)}</strong></div>)}</div><details className="crop-data-alternative"><summary>View comparison data as a table</summary><table><thead><tr><th scope="col">District</th><th scope="col">Value</th><th scope="col">Unit</th></tr></thead><tbody>{eligible.map(row => <tr key={row.id}><td>{row.original_district_name}</td><td>{valueLabel(row)}</td><td>{unitLabel(row)}</td></tr>)}</tbody></table></details></section>;
}

function Inspector({ observation, query }: { observation: CropObservation | null; query: ReturnType<typeof queryFrom> }) {
  if (!observation) return <EvidencePanel><EmptyState title="Select an observation">Open a district observation to inspect the source value, normalization, period and page-level evidence. No source-document preview is available.</EmptyState></EvidencePanel>;
  return <EvidencePanel><FocusHeading id="selected-observation-heading" /><article className="crop-evidence-detail"><Link className="detail-back" href={hrefFor(query, { selected: undefined })}>&larr; Back to observations</Link><span className="evidence-detail__overline">{observation.source_id} &middot; {observation.table_identifier}</span><h3 tabIndex={-1} id="selected-observation-heading">{observation.original_crop_name} / {observation.original_district_name}</h3><p className="crop-evidence-value"><strong>{valueLabel(observation)}</strong> <span>{unitLabel(observation)}</span></p><dl className="evidence-fields"><div><dt>Raw value</dt><dd>{observation.original_numeric_value ?? "Not reported"}</dd></div><div><dt>Normalized value</dt><dd>{observation.parsed_numeric_value ?? "Unresolved"}</dd></div><div><dt>Reference period</dt><dd>{observation.reference_period} &middot; {observation.season}</dd></div><div><dt>Original labels</dt><dd>{observation.original_district_name} &middot; {observation.original_crop_name}</dd></div><div><dt>Source page</dt><dd>Physical {observation.physical_pdf_page}{observation.printed_page ? ` &middot; printed ${observation.printed_page}` : ""}</dd></div><div><dt>Row / column</dt><dd><code>{observation.row_locator}</code><br /><code>{observation.column_locator}</code></dd></div><div><dt>Publisher</dt><dd>{observation.publisher}</dd></div><div><dt>Source fingerprint</dt><dd><Fingerprint value={observation.source_sha256} /></dd></div></dl>{observation.extraction_warnings.length > 0 && <p className="crop-warning">{observation.extraction_warnings.join(" &middot; ")}</p>}<Link className="crop-detail-link" href={detailHrefFor(query, observation.id)}>Open full evidence view &rarr;</Link></article></EvidencePanel>;
}

export default async function CropsPage({ searchParams }: { searchParams: Promise<RawParams> }) {
  const query = queryFrom(await searchParams);
  const readinessResult = await Promise.allSettled([researchApi.cropReadiness()]);
  const readiness = readinessResult[0].status === "fulfilled" ? readinessResult[0].value : null;
  if (!readiness) return <main id="main" tabIndex={-1} className="workspace-page content-container crop-page"><div className="workspace-intro"><span className="eyebrow"><span className="eyebrow-rule" />Research workspace / crop intelligence</span><h1>Crop intelligence</h1><p>Source-grounded production research with the evidence boundary kept visible.</p></div><ErrorState title="Backend unavailable">The crop readiness service could not be reached. No agricultural observations have been substituted.</ErrorState></main>;
  const available = readiness.state === "synthetic_test_dataset" || readiness.state === "authorized_genuine_dataset";
  const [rowsResult, districtsResult, categoriesResult, selectedResult] = available ? await Promise.allSettled([
    researchApi.cropObservations({ district: query.district, crop: query.crop, reference_period: query.reference_period, season: query.season, statistical_measure: query.statistical_measure, unit: query.unit, category_level: query.category_level as "individual" | "combined" | "all", review_status: query.review_status as CropObservation["review_status"], limit: PAGE_SIZE + 1, offset: query.offset }),
    researchApi.cropDistricts(), researchApi.cropCategories(), query.selected ? researchApi.cropEvidence(Number(query.selected)) : Promise.resolve(null),
  ]) : [];
  const rowsResponse = rowsResult && rowsResult.status === "fulfilled" ? rowsResult.value : [];
  const rows = rowsResponse.slice(0, PAGE_SIZE);
  const hasMore = rowsResponse.length > PAGE_SIZE;
  const districts = districtsResult && districtsResult.status === "fulfilled" ? districtsResult.value.values : [];
  const categories = categoriesResult && categoriesResult.status === "fulfilled" ? categoriesResult.value.values : [];
  const selected = selectedResult && selectedResult.status === "fulfilled" ? selectedResult.value : null;
  const apiFailure = rowsResult && rowsResult.status === "rejected";
  const synthetic = readiness.state === "synthetic_test_dataset";
  const previous = query.offset > 0 ? hrefFor(query, { offset: Math.max(0, query.offset - PAGE_SIZE), selected: undefined }) : null;
  const next = hasMore ? hrefFor(query, { offset: query.offset + PAGE_SIZE, selected: undefined }) : null;
  const cropOptions = categories.map(item => <option value={item} key={item}>{item === "total" ? "TOTAL &middot; combined category" : item}</option>);
  return <main id="main" tabIndex={-1} className="workspace-page content-container crop-page"><FocusReturnedRecord /><div className="workspace-intro"><span className="eyebrow"><span className="eyebrow-rule" />Research workspace / crop intelligence</span><h1>Crop intelligence</h1><p>Compare source-backed agricultural production observations by district while keeping period, unit and evidence in view.</p></div><ScopeDisclosure>Production volume is not yield or productivity. Observations remain historical extraction claims until a human review process establishes otherwise.</ScopeDisclosure>{synthetic ? <div className="synthetic-banner" role="status"><strong>SYNTHETIC DEMONSTRATION DATA</strong><span>{readiness.observation_count} fictional observations in an isolated test database. Not genuine agricultural research.</span></div> : <ReadinessBlock readiness={readiness} />}{available ? <><section className="crop-scope" aria-labelledby="crop-scope-heading"><div className="crop-section-head"><span>01 / Research scope</span><h2 id="crop-scope-heading">Production observations</h2><p>Current database context: {readiness.data_context === "genuine_authorized" ? "authorized genuine dataset" : "synthetic demonstration"}. The source table distinguishes individual crops from the combined TOTAL category.</p></div><dl className="crop-scope-grid"><div><dt>Reference period</dt><dd>{query.reference_period || "All available periods"}</dd></div><div><dt>Measure</dt><dd>{query.statistical_measure || "Production"}</dd></div><div><dt>Geography</dt><dd>{query.district || "All districts"}</dd></div><div><dt>Unit</dt><dd>{query.unit || "All compatible units"}</dd></div></dl></section><form className="crop-filters" action="/workspace/crops" method="get" aria-label="Crop research filters"><label className="field"><span>District</span><select name="district" defaultValue={query.district}><option value="">All districts</option>{districts.map(item => <option value={item} key={item}>{item}</option>)}</select></label><label className="field"><span>Crop / category</span><select name="crop" defaultValue={query.crop}><option value="">All crops and categories</option>{cropOptions}</select></label><label className="field"><span>Reference period</span><input name="reference_period" defaultValue={query.reference_period} placeholder="e.g. 2022-23" maxLength={50} /></label><label className="field"><span>Season</span><input name="season" defaultValue={query.season} placeholder="e.g. KHARIF" maxLength={30} /></label><label className="field"><span>Category handling</span><select name="category_level" defaultValue={query.category_level}><option value="all">Individual + combined rows</option><option value="individual">Individual crops only</option><option value="combined">Combined TOTAL only</option></select></label><label className="field"><span>Review status</span><select name="review_status" defaultValue={query.review_status}><option value="">All statuses</option><option value="extracted">Extracted</option><option value="needs_review">Needs review</option><option value="human_verified">Human verified</option><option value="rejected">Rejected</option></select></label><button className="filter-submit" type="submit">Apply filters</button><Link className="filter-clear" href="/workspace/crops">Clear all</Link></form><div className={`crop-workspace-panels${apiFailure ? " crop-workspace-panels--error" : ""}`}><section className="crop-results-panel" aria-labelledby="crop-results-heading"><div className="panel-bar"><h2 id="crop-results-heading">Observations <span>/{rows.length} shown</span></h2></div>{apiFailure ? <ErrorState title="Observations unavailable">The crop API did not return a result. No local or synthetic fallback has been used.</ErrorState> : rows.length === 0 ? <EmptyState title="No observations match this scope">Clear or adjust the filters. Empty results are not evidence of zero production.</EmptyState> : <><ObservationTable rows={rows} query={query} /><div className="crop-pagination">{previous ? <Link href={previous}>&larr; Previous</Link> : <span>First page</span>}<span>Rows {query.offset + 1}&ndash;{query.offset + rows.length}</span>{next ? <Link href={next}>Next &rarr;</Link> : <span>End of results</span>}</div></>}</section><Inspector observation={selected} query={query} /></div><ComparisonStrip rows={rows} /></> : <section className="crop-unavailable"><EmptyState title="Crop dataset not yet available">The source has been prepared, but an authorized crop dataset is not available for research in the current database. No prepared candidate values or synthetic observations are being substituted.</EmptyState></section>}</main>;
}
