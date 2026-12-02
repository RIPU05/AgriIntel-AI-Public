import { EmptyState, ScopeDisclosure } from "@/components/foundation";

export const metadata = { title: "Sources" };

export default function SourcesPage() { return <main id="main" className="workspace-page content-container"><div className="workspace-intro"><span className="eyebrow"><span className="eyebrow-rule" />Research workspace</span><h1>Sources</h1><p>Source identity and provenance will lead this workspace.</p></div><ScopeDisclosure>The current API lists persisted sources but cannot discover registered sources before their first import. Arbitrary source registration and PDF preview are unavailable.</ScopeDisclosure><EmptyState title="Source catalogue not connected">This foundation does not fetch or invent source records.</EmptyState></main>; }
