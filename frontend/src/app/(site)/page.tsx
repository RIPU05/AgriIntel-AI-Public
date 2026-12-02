import { ActionLink, ScopeDisclosure, SectionHeading } from "@/components/foundation";

export default function HomePage() {
  return <main id="main">
    <section className="home-hero">
      <div className="home-hero__copy">
        <span className="eyebrow"><span className="eyebrow-rule" />A historical FPO research workspace</span>
        <h1>Know where each<br />claim <em>came from.</em></h1>
        <p>A district-level research workspace designed to keep the source, the extracted row, and the human decision in view.</p>
        <div className="hero-actions"><ActionLink href="/workspace/explore">Explore the workspace</ActionLink><ActionLink href="/methodology" secondary>How the evidence trail works</ActionLink></div>
        <p className="hero-boundary">Historical source material <span>·</span> Local research prototype <span>·</span> Not a current FPO directory</p>
      </div>
      <div className="home-hero__media" role="img" aria-label="Reserved for permission-cleared documentary agricultural photography"><span>Documentary agricultural photograph pending rights review</span></div>
    </section>
    <section className="home-method" aria-labelledby="method-heading"><div className="content-container"><SectionHeading eyebrow="The evidence method" title="From the original record to a review-ready value.">The original value, its normalized form, source locator and review status remain distinguishable.</SectionHeading><div className="method-placeholder" aria-label="Method summary, not a source document"><span>Source identity</span><span>Original value</span><span>Normalized value</span><span>Review state</span></div></div></section>
    <div className="content-container home-disclosure"><ScopeDisclosure>This frontend is a foundation for local historical FPO research. It does not provide a current FPO directory, public service, or automatic verification.</ScopeDisclosure></div>
  </main>;
}
