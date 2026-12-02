import { SectionHeading, ScopeDisclosure } from "@/components/foundation";

export const metadata = { title: "Research scope" };

export default function ResearchScopePage() {
  return <main id="main" className="simple-page content-container"><SectionHeading eyebrow="Current research scope" title="Historical FPO records first.">The local backend supports a limited, source-backed historical FPO research workflow.</SectionHeading><div className="prose-block"><p>Registered-source ingestion, record retrieval, evidence views and review history are available locally. The frontend workspace is being built in focused milestones.</p><p>Crop production, markets, infrastructure, current FPO operation and nationwide coverage are not established by this dataset.</p></div><ScopeDisclosure>Do not use historical listings as proof of a producer organization’s current operation.</ScopeDisclosure></main>;
}
