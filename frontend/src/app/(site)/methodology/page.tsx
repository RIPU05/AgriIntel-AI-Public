import { SectionHeading, ScopeDisclosure } from "@/components/foundation";

export const metadata = { title: "Methodology" };

export default function MethodologyPage() {
  return <main id="main" className="simple-page content-container"><SectionHeading eyebrow="Research method" title="Source first. Interpretation second.">A record remains linked to the source and the human review history that supports its use.</SectionHeading><div className="prose-block"><h3>Keep the original claim</h3><p>Publisher, original URL, retrieval date, page or row locator, excerpt and raw value are kept distinct from normalized fields.</p><h3>Make uncertainty legible</h3><p>Extracted is not human verified. Missing, not reported, zero and conflicting claims must not be collapsed into one state.</p><h3>Review deliberately</h3><p>Human verification requires an evidence-checked decision and history. The current local prototype does not authenticate reviewers.</p></div><ScopeDisclosure>This page explains the method; it is not a claim that any individual record has been verified.</ScopeDisclosure></main>;
}
