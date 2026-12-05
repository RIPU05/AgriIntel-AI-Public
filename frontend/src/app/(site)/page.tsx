import { ArrowDownRight, ArrowRight, FileSearch, MapPinned, ScanSearch, ShieldCheck } from "lucide-react";
import { AgriculturalHeroImage } from "@/components/agricultural-hero-image";
import { ActionLink, StatusIndicator } from "@/components/foundation";
import "./homepage.css";

const steps = [
  ["01", "Original source", "Publisher, retrieval date and page or row locator stay attached."],
  ["02", "Extracted value", "The exact source text remains visible, even when ambiguous."],
  ["03", "Normalized value", "A research-ready form stays separate from the original."],
  ["04", "Human review", "A person checks evidence and records a reason before verification."],
];

const workflow = [
  { icon: MapPinned, label: "Find historical records", detail: "Authorized operators can search the restricted historical FPO slice by name or district. A district filter is not a claim of coverage." },
  { icon: FileSearch, label: "Inspect the original evidence", detail: "Read source identity, original locator and stored excerpt beside the claim." },
  { icon: ScanSearch, label: "Review extracted values", detail: "Compare the original text with its normalized form; unresolved fields remain visible." },
  { icon: ShieldCheck, label: "Preserve uncertainty", detail: "Keep conflicts and review history. Extraction never looks like human verification." },
];

export default function HomePage() {
  return <main id="main" tabIndex={-1} className="e3-home">
    <section className="e3-hero" aria-labelledby="home-title">
      <AgriculturalHeroImage desktopSrc="/images/hero-desktop.webp" mobileSrc="/images/hero-mobile.webp" />
      <div className="e3-hero__content">
        <span className="e3-overline"><span className="e3-rule" />Evidence-first agricultural research workspaces</span>
        <h1 id="home-title">Know where each<br className="e3-desktop-break" /> claim <em>came from.</em></h1>
        <p className="e3-hero__intro">A district-level research workspace designed to keep the source, the extracted row, and the human decision in view.</p>
        <div className="e3-hero__actions"><ActionLink href="/workspace/explore">Explore the workspace</ActionLink><ActionLink href="/methodology" secondary>How the evidence trail works</ActionLink></div>
        <p className="e3-hero__scope">Historical source material <span>·</span> Local research prototype <span>·</span> Not a current FPO directory</p>
      </div>
    </section>

    <section className="e3-evidence" aria-labelledby="evidence-title">
      <div className="e3-evidence__intro"><span className="e3-overline"><span className="e3-rule" />The evidence method</span><h2 id="evidence-title">From the original record<br />to a review-ready value.</h2><p>See raw text beside its interpretation, with the source and uncertainty still attached.</p><span className="e3-evidence__label">Illustrative interface example · not a source record</span></div>
      <div className="e3-evidence__demo" aria-label="Illustrative evidence transformation">
        <div className="e3-evidence__demo-top"><span>AgriIntel / evidence trail</span><span>Method illustration only</span></div>
        <ol className="e3-evidence__steps">{steps.map(([number, title, detail]) => <li key={number}><span>{number}</span><div><strong>{title}</strong><p>{detail}</p></div></li>)}</ol>
        <div className="e3-evidence__comparison"><div><span>Original date text</span><strong>“16.Xxx.20”</strong></div><ArrowRight aria-hidden="true" size={20} /><div><span>Normalized date</span><strong>Not parsed</strong></div><div className="e3-evidence__status"><span>Research status</span><StatusIndicator status="needs_review" /></div></div>
        <p className="e3-evidence__provenance">No real publisher, URL, page, row or document is represented. A genuine record would show available source metadata and review history.</p>
      </div>
    </section>

    <section className="e3-workflow" aria-labelledby="workflow-title"><div className="e3-container"><div className="e3-workflow__heading"><span className="e3-overline"><span className="e3-rule" />How AgriIntel works</span><h2 id="workflow-title">A clearer path from claim to evidence.</h2><p>Each step keeps the research question in view without promoting an extraction to a verified fact.</p></div><ol className="e3-workflow__list">{workflow.map(({ icon: Icon, label, detail }, index) => <li key={label}><span className="e3-workflow__number">0{index + 1}</span><Icon aria-hidden="true" size={22} strokeWidth={1.5} /><div><h3>{label}</h3><p>{detail}</p></div></li>)}</ol></div></section>

    <section className="e3-scope" aria-labelledby="scope-title"><div className="e3-container e3-scope__grid"><div><span className="e3-overline"><span className="e3-rule" />Current research scope</span><h2 id="scope-title">Historical FPO records.<br /><em>Nothing implied beyond them.</em></h2></div><div><p>The local backend supports registered-source ingestion, historical FPO record retrieval, evidence views and review history. A historical listing does not establish current operation.</p><p>Crop, market and infrastructure workspaces are implemented, but genuine datasets remain unavailable pending source permission and activation.</p><ActionLink href="/research-scope" secondary>Read the research scope</ActionLink></div></div></section>

    <section className="e3-workspace" aria-labelledby="workspace-title"><div className="e3-container e3-workspace__grid"><div className="e3-workspace__copy"><span className="e3-overline"><span className="e3-rule" />The research workspace</span><h2 id="workspace-title">The record and its evidence, side by side.</h2><p>Explore is designed around compact results and an evidence inspector. Historical FPO search and record selection are available to authorized operators; other domains disclose actual dataset readiness.</p><ActionLink href="/workspace/explore">View the workspace shell</ActionLink></div><div className="e3-workspace__preview" aria-label="Workspace structure preview, not live data"><div className="e3-workspace__preview-bar">FPO records <span>Evidence inspector</span></div><div className="e3-workspace__preview-body"><div><span>Search and filter</span><strong>Historical records</strong><p>Results connect to source-backed claims.</p></div><div><span>Inspect before use</span><strong>Evidence and review state</strong><p>No record or document is simulated here.</p></div></div></div></div></section>

    <section className="e3-final" aria-labelledby="final-title"><div className="e3-container e3-final__grid"><div><span className="e3-overline"><span className="e3-rule" />Research with context</span><h2 id="final-title">Keep the source in view.</h2><p>Start with the method, or open the local workspace shell to see how evidence-first research is taking shape.</p></div><div className="e3-final__actions"><ActionLink href="/workspace/explore">Explore the workspace</ActionLink><a href="/methodology" className="e3-final__link">Read the methodology <ArrowDownRight aria-hidden="true" size={17} /></a></div></div></section>

  </main>;
}
