import { ScopeDisclosure } from "@/components/foundation";
import type { ReviewReadiness } from "@/lib/api";

export function ReviewReadinessPanel({ readiness }: { readiness: ReviewReadiness | null }) {
  if (!readiness) return <ScopeDisclosure>The local review API is unavailable. Readiness is unknown and no review decision can be submitted.</ScopeDisclosure>;
  if (readiness.state === "migration_required") return <ScopeDisclosure>Review is read-only for this database: its schema needs an explicit upgrade before writes. No upgrade is performed from the browser. Reviewer identity is not authenticated.</ScopeDisclosure>;
  if (!readiness.writes_enabled) return <ScopeDisclosure>Review is in read-only mode. {readiness.prerequisites.join("; ")}. No decision control is enabled.</ScopeDisclosure>;
  if (readiness.data_context !== "isolated_test_copy") return <ScopeDisclosure>Local review mode is available, but this milestone only permits submissions against an isolated test copy. Genuine-data decisions remain disabled here.</ScopeDisclosure>;
  return <aside className="test-copy-banner"><strong>Isolated test copy — review writes available locally</strong><span>Decisions here are workflow tests, not genuine human verification of the original research database. Reviewer names are self-reported.</span></aside>;
}
