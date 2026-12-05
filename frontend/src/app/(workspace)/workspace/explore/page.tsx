import { EmptyState, EvidencePanel, ScopeDisclosure } from "@/components/foundation";
import { RecordResults } from "@/components/record-results";
import { WorkspaceFilters } from "@/components/workspace-filters";
import { FocusReturnedRecord } from "@/components/workspace-focus";
import { ApiError, researchApi } from "@/lib/api";
import { PAGE_SIZE, parseWorkspaceQuery, type RawSearchParams } from "@/lib/workspace-query";

export const metadata = { title: "Explore historical FPO records" };

export default async function ExplorePage({ searchParams }: { searchParams: Promise<RawSearchParams> }) {
  const query = parseWorkspaceQuery(await searchParams);
  const [recordResult, districtResult, readinessResult] = await Promise.allSettled([
    researchApi.records({ ...query, limit: PAGE_SIZE + 1 }),
    researchApi.districts(),
    researchApi.researchReadiness(),
  ]);
  const returned = recordResult.status === "fulfilled" ? recordResult.value : [];
  const records = returned.slice(0, PAGE_SIZE);
  const districts = districtResult.status === "fulfilled" ? districtResult.value : [];
  const synthetic = readinessResult.status === "fulfilled" && readinessResult.value.data_context === "synthetic";
  const failure = recordResult.status === "rejected" ? recordResult.reason : undefined;
  const error = failure instanceof ApiError && failure.status === 0 ? "Local research API unavailable" : failure ? "Could not load historical records" : undefined;

  return <main id="main" tabIndex={-1} className="workspace-page content-container live-explore"><FocusReturnedRecord /><div className="workspace-intro"><span className="eyebrow"><span className="eyebrow-rule" />Research workspace / historical FPO research</span><h1>FPO records <em>(historical)</em></h1><p>Search persisted source-backed rows, then inspect the original evidence and review state before use.</p></div><ScopeDisclosure>These are selected historical source rows, not a current or comprehensive FPO directory. An extracted record has not been human verified.</ScopeDisclosure>{synthetic && <div className="synthetic-banner" role="status"><strong>SYNTHETIC DEMONSTRATION DATA</strong><span>Fictional FPO records in an isolated test database.</span></div>}
    <WorkspaceFilters query={query} districts={districts} districtsUnavailable={districtResult.status === "rejected"} />
    <div className={`workspace-panels workspace-panels--live${error ? " workspace-panels--error" : ""}`}><RecordResults records={records} query={query} hasMore={returned.length > PAGE_SIZE} error={error} />{!error && <div className="preview-inspector"><EvidencePanel><EmptyState title="Select a record">Open a result to inspect its source, raw and normalized values, uncertainty and review history. No PDF preview is available.</EmptyState></EvidencePanel></div>}</div>
  </main>;
}
