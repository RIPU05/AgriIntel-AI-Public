import { EmptyState, ScopeDisclosure } from "@/components/foundation";

export const metadata = { title: "Reports" };

export default function ReportsPage() { return <main id="main" className="workspace-page content-container"><div className="workspace-intro"><span className="eyebrow"><span className="eyebrow-rule" />Research workspace</span><h1>Reports</h1><p>A future place for findings with attached provenance.</p></div><ScopeDisclosure>Workspace reports and exports are not available. The existing XLSX export is a local CLI path, not a download API.</ScopeDisclosure><EmptyState title="No report service yet">There is no report storage or workspace export endpoint to connect.</EmptyState></main>; }
