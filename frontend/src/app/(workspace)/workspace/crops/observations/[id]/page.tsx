import Link from "next/link";
import { ErrorState, EvidencePanel, ScopeDisclosure } from "@/components/foundation";
import { FocusHeading } from "@/components/workspace-focus";
import { ApiError, researchApi } from "@/lib/api";

export const metadata = { title: "Crop observation evidence" };

function unitLabel(observation: { normalized_unit: string | null; original_unit: string | null }) {
  if (observation.normalized_unit === "metric_tonne") return `metric tonnes${observation.original_unit ? ` (${observation.original_unit})` : ""}`;
  return observation.normalized_unit || observation.original_unit || "Unit unresolved";
}

function Fingerprint({ value }: { value: string }) {
  return <details className="crop-fingerprint"><summary><code>{value.slice(0, 12)}…{value.slice(-8)}</code></summary><code>{value}</code></details>;
}

export default async function CropObservationPage({ params, searchParams }: { params: Promise<{ id: string }>; searchParams: Promise<Record<string, string | string[] | undefined>> }) {
  const { id } = await params;
  const search = await searchParams;
  const returnQuery = new URLSearchParams();
  for (const key of ["district", "crop", "reference_period", "season", "category_level", "review_status", "offset"]) {
    const item = search[key];
    const value = Array.isArray(item) ? item[0] : item;
    if (value) returnQuery.set(key, value);
  }
  const back = `/workspace/crops${returnQuery.toString() ? `?${returnQuery.toString()}` : ""}`;
  const result = await researchApi.cropEvidence(Number(id)).then(value => ({ value })).catch(error => ({ error }));
  if ("error" in result) {
    const unavailable = result.error instanceof ApiError && result.error.status === 0;
    return <main id="main" tabIndex={-1} className="workspace-page content-container crop-detail-page"><div className="workspace-intro"><span className="eyebrow"><span className="eyebrow-rule" />Research workspace / crop intelligence</span><h1>Observation evidence</h1></div><ErrorState title={unavailable ? "Backend unavailable" : "Observation not found"}>{unavailable ? "The local crop API could not be reached. No observation has been substituted." : "This observation is not available in the current database."}</ErrorState><Link className="detail-back" href={back}>← Return to crop intelligence</Link></main>;
  }
  const observation = result.value;
  const display = observation.parsed_numeric_value === null ? "Unresolved" : observation.original_numeric_value ?? observation.parsed_numeric_value;
  return <main id="main" tabIndex={-1} className="workspace-page content-container crop-detail-page"><FocusHeading id="crop-observation-heading" /><div className="workspace-intro"><span className="eyebrow"><span className="eyebrow-rule" />Research workspace / crop intelligence / evidence</span><h1 id="crop-observation-heading" tabIndex={-1}>Observation evidence</h1><p>Source metadata and extracted values are shown together. This is not a source-document preview.</p></div><ScopeDisclosure>Historical extraction is not human verification. Review status is preserved from the database and no correction is applied here.</ScopeDisclosure><EvidencePanel><article className="crop-evidence-detail crop-evidence-detail--page"><Link className="detail-back" href={back}>← Return to crop observations</Link><span className="evidence-detail__overline">{observation.source_id} · {observation.table_identifier}</span><h2>{observation.original_crop_name} / {observation.original_district_name}</h2><p className="crop-evidence-value"><strong>{display}</strong> <span>{unitLabel(observation)}</span></p><dl className="evidence-fields"><div><dt>Raw value</dt><dd>{observation.original_numeric_value ?? "Not reported"}</dd></div><div><dt>Normalized value</dt><dd>{observation.parsed_numeric_value ?? "Unresolved"}</dd></div><div><dt>Period / season</dt><dd>{observation.reference_period} · {observation.season}</dd></div><div><dt>District / crop as printed</dt><dd>{observation.original_district_name} · {observation.original_crop_name}</dd></div><div><dt>Source unit</dt><dd>{observation.original_unit || "Unresolved"}</dd></div><div><dt>Physical / printed page</dt><dd>{observation.physical_pdf_page} / {observation.printed_page ?? "Not reported"}</dd></div><div><dt>Table identifier</dt><dd><code>{observation.table_identifier}</code><br />{observation.table_title}</dd></div><div><dt>Row / column locator</dt><dd><code>{observation.row_locator}</code><br /><code>{observation.column_locator}</code></dd></div><div><dt>Publisher</dt><dd>{observation.publisher}</dd></div><div><dt>Source URL</dt><dd><a href={observation.original_url} target="_blank" rel="noreferrer">Official source link ↗</a></dd></div><div><dt>Source fingerprint</dt><dd><Fingerprint value={observation.source_sha256} /></dd></div><div><dt>Review status</dt><dd>{observation.review_status}</dd></div></dl>{observation.extraction_warnings.length > 0 && <div className="crop-warning"><strong>Extraction warnings</strong><p>{observation.extraction_warnings.join(" · ")}</p></div>}{observation.quality_issues.length > 0 && <div className="crop-warning"><strong>Quality issues</strong><p>{observation.quality_issues.join(" · ")}</p></div>}</article></EvidencePanel></main>;
}
