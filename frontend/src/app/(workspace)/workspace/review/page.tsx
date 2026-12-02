import { EmptyState, ScopeDisclosure } from "@/components/foundation";

export const metadata = { title: "Review" };

export default function ReviewPage() { return <main id="main" className="workspace-page content-container"><div className="workspace-intro"><span className="eyebrow"><span className="eyebrow-rule" />Research workspace</span><h1>Review uncertainty</h1><p>Review decisions must remain tied to evidence and a documented reason.</p></div><ScopeDisclosure>Genuine-data approval is unavailable until trusted reviewer identity and the explicit database upgrade can be established. This frontend has no enabled review write control.</ScopeDisclosure><EmptyState title="Review queue not connected">The queue and evidence interactions are planned for a focused implementation milestone.</EmptyState></main>; }
