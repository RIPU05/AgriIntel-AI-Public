"use client";

import { useState } from "react";
import type { AIAnalysisResponse, AIFinding, AIReadiness } from "@/lib/api";

const defaultQuestion = "What does this source row support, and what remains unresolved?";

export function EvidenceAIAnalysis({ recordId, readiness }: { recordId: number; readiness: AIReadiness | null }) {
  const [question, setQuestion] = useState(defaultQuestion);
  const [result, setResult] = useState<AIAnalysisResponse | null>(null);
  const [pending, setPending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const available = Boolean(readiness?.enabled && readiness.data_context === "synthetic_fixture");
  async function analyze() {
    if (pending || !available) return;
    setPending(true); setError(null); setResult(null);
    try {
      const response = await fetch(`/workspace/explore/fpos/${recordId}/analysis`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: question.trim() }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(typeof data.error === "string" ? data.error : "Analysis failed.");
      setResult(data as AIAnalysisResponse);
    } catch (cause) { setError(cause instanceof Error ? cause.message : "Analysis failed."); }
    finally { setPending(false); }
  }
  function findings(title: string, items: AIFinding[]) {
    return items.length > 0 && <section className="ai-findings"><h5>{title}</h5><ul>{items.map((item, index) =>
      <li key={`${title}-${index}`}><span className="ai-kind">{item.kind.replaceAll("_", " ")}</span><p>{item.text}</p><div className="ai-refs">Evidence: {item.evidence_ids.map(id =>
        <a key={id} href={`#ai-fact-${id}`}>{id}</a>)}</div></li>)}</ul></section>;
  }
  return <section className="evidence-ai" aria-labelledby="evidence-ai-heading"><header><span>Advisory / evidence intelligence</span><h4 id="evidence-ai-heading">AI evidence analysis</h4><p>Analysis is a research aid, never verification. Source material is untrusted data. Suggested corrections require separate human review.</p></header>
    {!readiness ? <p className="ai-unavailable">AI readiness is unknown because the local API is unavailable. No request can be sent.</p>
      : !available ? <p className="ai-unavailable">Analysis unavailable for this record. {readiness.prerequisites.join("; ") || "Only explicitly permitted synthetic evidence may be processed"}. Genuine SFAC records and excerpts are not authorized for external processing.</p>
      : <div className="ai-request"><p>{readiness.provider === "test" ? "Deterministic test provider only — no model call." : "External OpenAI processing of synthetic evidence is configured; a request may incur API charges."} Only bounded synthetic facts are sent when you explicitly request analysis.</p><label>Research question<textarea value={question} maxLength={200} rows={3} onChange={event => setQuestion(event.target.value)} /></label><button type="button" className="review-submit" onClick={analyze} disabled={pending || !question.trim()}>{pending ? "Analyzing…" : result || error ? "Retry analysis" : "Analyze evidence"}</button></div>}
    {error && <p className="review-error" role="alert">{error}</p>}
    {result && <div className="ai-result" aria-live="polite"><strong className="ai-result__label">{result.test_output ? "TEST PROVIDER OUTPUT — not model-generated" : "Model-generated advisory analysis"}</strong><p>{result.analysis.summary}</p>{result.analysis.abstained && <p className="ai-abstain">The analysis abstained from unsupported conclusions.</p>}
      {findings("Supported observations", result.analysis.observations)}{findings("Potential inconsistencies", result.analysis.inconsistencies)}{findings("Unresolved questions", result.analysis.unresolved_questions)}
      {result.analysis.suggestions.length > 0 && <section className="ai-findings"><h5>Advisory normalized-value suggestions</h5><ul>{result.analysis.suggestions.map((item,index) => <li key={index}><strong>{item.field.replaceAll("_"," ")}: {item.proposed_value}</strong><p>{item.reason}</p><div className="ai-refs">Evidence: {item.evidence_ids.map(id => <a key={id} href={`#ai-fact-${id}`}>{id}</a>)}</div><small>Not applied to the research record.</small></li>)}</ul></section>}
      <section className="ai-fact-list"><h5>Supplied evidence facts</h5><dl>{result.facts.map(fact => <div key={fact.id} id={`ai-fact-${fact.id}`}><dt>{fact.label} <code>{fact.id}</code></dt><dd>{fact.value}</dd></div>)}</dl></section>
      <section className="ai-followup"><h5>Limitations and human review</h5><ul>{[...result.analysis.limitations, ...result.analysis.human_review_steps].map((text,index) => <li key={index}>{text}</li>)}</ul></section>
      {(result.usage_input_tokens !== null || result.usage_output_tokens !== null) && <p className="ai-usage">Provider-reported tokens: input {result.usage_input_tokens ?? "not reported"}, output {result.usage_output_tokens ?? "not reported"}.</p>}
    </div>}
  </section>;
}
