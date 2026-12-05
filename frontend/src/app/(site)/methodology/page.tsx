import { ActionLink, ScopeDisclosure, StatusIndicator } from "@/components/foundation";

export const metadata = {
  title: "Research methodology",
  description: "How AgriIntel AI preserves source identity, raw and normalized values, uncertainty, and human review in historical FPO research.",
};

const stages = [
  { number: "I", title: "Establish the source", steps: [
    ["Identify eligible material", "Use permitted official material, public downloads or supplied files. A search result is a lead, not claim evidence."],
    ["Register identity and provenance", "Retain publisher, title, original URL or file identity, publication date when known, retrieval date, reference-period note and file fingerprint."],
    ["Extract candidate records", "The local importer takes a reviewed CSV/XLSX file with its matching registered PDF. Parsing produces candidates, not approvals."],
  ] },
  { number: "II", title: "Keep interpretation reversible", steps: [
    ["Preserve original values", "Store source text and row fields before changing spelling, format or date interpretation."],
    ["Normalize structured values", "Keep the normalized form beside the raw value. An unparsed date stays unresolved rather than becoming zero or a guessed date."],
    ["Flag missing or conflicting information", "Distinguish not reported from zero. Possible duplicates and different claims remain separate for comparison."],
  ] },
  { number: "III", title: "Review the claim", steps: [
    ["Inspect supporting evidence", "Read the source identity, page or row locator, stored excerpt, raw value and relevant reference period together."],
    ["Apply human judgment", "A reviewer must check evidence and give a reason. Extraction, normalization and conflict flags never verify a claim by themselves."],
    ["Preserve decision history", "A review event records the action, reason, prior and new status, and changed normalized values. The original source row remains intact."],
  ] },
];

export default function MethodologyPage() {

  return <main id="main" tabIndex={-1} className="research-page method-page">
    <header className="research-page__header research-page__header--method"><div className="research-container research-page__header-grid"><div><span className="research-eyebrow">Research method / 01</span><h1>Evidence before conclusion.</h1></div><div className="research-page__lead"><p>AgriIntel AI is designed to keep a historical claim connected to what its source actually says, how a value was interpreted and whether a human has reviewed it.</p><p className="research-page__quiet">An extracted record is not a verified finding.</p></div></div></header>

    <section className="research-container method-sequence" aria-labelledby="method-sequence-title"><div className="method-sequence__intro"><span className="research-eyebrow">The claim lifecycle</span><h2 id="method-sequence-title">Nine checks, one traceable record.</h2><p>Each step adds context. None erases the original evidence or silently promotes a candidate to verified.</p></div><div className="method-sequence__stages">{stages.map((stage, stageIndex) => <section key={stage.number} className="method-stage" aria-labelledby={`stage-${stage.number}`}><div className="method-stage__heading"><span>{stage.number}</span><h3 id={`stage-${stage.number}`}>{stage.title}</h3></div><ol start={stageIndex * 3 + 1}>{stage.steps.map(([title, detail], stepIndex) =><li key={title}><span className="method-stage__step">{String(stageIndex * 3 + stepIndex + 1).padStart(2, "0")}</span><div><h4>{title}</h4><p>{detail}</p></div></li>)}</ol></section>)}</div></section>

    <section className="method-boundary" aria-labelledby="method-boundary-title"><div className="research-container method-boundary__grid"><div><span className="research-eyebrow">The verification boundary</span><h2 id="method-boundary-title">Automation prepares the record. A person makes the decision.</h2><p>PDF text extraction and structured import can help find and normalize candidate fields. Deterministic checks can flag possible conflicts. None can establish that a historical listing is current, or that a claim is correct without inspecting its evidence.</p></div><div className="method-boundary__states"><p className="research-micro">State vocabulary examples — not actual records</p><dl><div><dt><StatusIndicator status="extracted" /></dt><dd>Captured from a source; not human verified.</dd></div><div><dt><StatusIndicator status="needs_review" /></dt><dd>Unresolved value or candidate conflict requires attention.</dd></div><div><dt><StatusIndicator status="human_verified" /></dt><dd>Only after an evidence-checked human decision is recorded.</dd></div><div><dt><StatusIndicator status="rejected" /></dt><dd>Rejected with a reason; prior evidence remains available.</dd></div></dl></div></div></section>

    <section className="research-container method-capability" aria-labelledby="method-capability-title"><div><span className="research-eyebrow">Implemented and pending</span><h2 id="method-capability-title">What the local system can show today.</h2></div><div className="method-capability__body"><p>Read-only API routes expose persisted source metadata, records, an evidence view, a review queue and event history. The local import path requires a registered source and matching original PDF; the XLSX export is currently CLI-only.</p><ScopeDisclosure>Genuine-data review writes are gated by an explicit database upgrade, and reviewer names in the local version are self-reported—not authenticated identities. There is no browser PDF preview, public live service or automatic human verification.</ScopeDisclosure><div className="research-link-row"><ActionLink href="/research-scope" secondary>See the current research scope</ActionLink><ActionLink href="/workspace/explore">View the workspace shell</ActionLink></div></div></section>
  </main>;
}
