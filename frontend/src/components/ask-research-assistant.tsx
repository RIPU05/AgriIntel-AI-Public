"use client";

import { useState } from "react";
import type { ResearchReadiness, ResearchResponse } from "@/lib/api";

const examples = [
  "Compare historical FPO records by district.",
  "Which registration dates remain unresolved?",
  "Which records require further review?",
  "What agricultural sources are available?",
  "Which crop production observations are available?",
  "Which historical market arrivals are available?",
  "Which warehouse directory, cold-storage and project records are available?",
  "What information needs further research?",
];

function intentLabel(intent: ResearchResponse["intent"]): string {
  return intent.replaceAll("_", " ");
}

function referenceHref(reference: ResearchResponse["evidence_references"][number]): string {
  const paths = {
    fpo: "/workspace/explore/fpos",
    crop: "/workspace/crops/observations",
    market: "/workspace/markets/arrivals",
    warehouse: "/workspace/infrastructure/warehouses",
    cold_storage: "/workspace/infrastructure/cold-storage",
    project: "/workspace/infrastructure/projects",
  };
  return `${paths[reference.domain]}/${reference.record_id}`;
}

export function AskResearchAssistant({ readiness, districts, unavailable }: { readiness: ResearchReadiness | null; districts: string[]; unavailable: boolean }) {
  const [question, setQuestion] = useState("");
  const [district, setDistrict] = useState("");
  const [search, setSearch] = useState("");
  const [result, setResult] = useState<ResearchResponse | null>(null);
  const [pending, setPending] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (pending || !question.trim()) return;
    setPending(true); setError(null); setResult(null);
    try {
      const response = await fetch("/workspace/ask/query", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ question: question.trim(), district: district || undefined, search: search.trim() || undefined, limit: 25 }) });
      const payload = await response.json() as ResearchResponse | { error?: string };
      if (!response.ok) throw new Error("error" in payload && payload.error ? payload.error : "The research query failed.");
      setResult(payload as ResearchResponse);
    } catch (cause) { setError(cause instanceof Error ? cause.message : "The research query failed."); }
    finally { setPending(false); }
  }

  return <section className="ask-console" aria-labelledby="ask-console-heading">
    <div className="ask-console__form">
      <div className="ask-console__topline"><span>Research instrument</span><span className="ask-mode">{readiness?.response_mode === "deterministic_offline" ? "Offline deterministic" : "Unavailable"}</span></div>
      <h2 id="ask-console-heading">Frame a question against the evidence we have</h2>
      <p className="ask-console__lede">Choose a prompt or write your own. The assistant will use predefined read-only operations and disclose when the dataset cannot answer.</p>
      <form onSubmit={submit}>
        <label className="ask-question"><span>Research question</span><textarea value={question} onChange={event => setQuestion(event.target.value)} maxLength={300} rows={4} placeholder="For example: compare historical FPO records by district" /></label>
        <div className="ask-scope-row"><label className="field"><span>Optional exact district label</span><select value={district} onChange={event => setDistrict(event.target.value)}><option value="">All available districts</option>{districts.map(item => <option value={item} key={item}>{item}</option>)}</select></label><label className="field"><span>FPO name contains</span><input type="search" value={search} maxLength={200} onChange={event => setSearch(event.target.value)} placeholder="Optional name search" /></label><button className="filter-submit" type="submit" disabled={pending || !question.trim()}>{pending ? "Calculating…" : result || error ? "Run again" : "Ask the research table"}</button></div>
      </form>
      {error && <p className="ask-error" role="alert">{error}</p>}
      {unavailable && <p className="ask-error" role="alert">The local research API is unavailable. No answer has been substituted.</p>}
      {readiness?.data_context === "synthetic" && <div className="synthetic-banner" role="status"><strong>SYNTHETIC DEMONSTRATION DATA</strong><span>All displayed observations are fictional test records.</span></div>}
      {readiness?.data_context === "mixed" && <div className="synthetic-banner" role="status"><strong>SYNTHETIC DATA PRESENT</strong><span>Inspect each source identity before using a result.</span></div>}
      {readiness && <p className="ask-evidence-note">Current database availability: {readiness.dataset_scope}</p>}
    </div>
    <aside className="ask-examples" aria-labelledby="ask-examples-heading"><span className="ask-examples__eyebrow">Supported starting points</span><h3 id="ask-examples-heading">Questions about stored evidence and availability</h3><div>{examples.map(example => <button type="button" key={example} onClick={() => setQuestion(example)}>{example}<span aria-hidden="true">↗</span></button>)}</div><p>Only available datasets are searched; unavailable domains are disclosed.</p></aside>
    {result && <ResearchAnswer result={result} />}
  </section>;
}

function ResearchAnswer({ result }: { result: ResearchResponse }) {
  return <section className="ask-answer" aria-live="polite" aria-labelledby="ask-answer-heading">
    <div className="ask-answer__header"><span className="ask-examples__eyebrow">01 / Returned finding</span><span className="ask-mode">{result.response_mode.replaceAll("_", " ")}</span><h2 id="ask-answer-heading">{result.answer_summary}</h2><p>Interpreted intent: <strong>{intentLabel(result.intent)}</strong>{result.abstained ? " · limited by available evidence" : ""}</p></div>
    {result.metrics.length > 0 && <div className="ask-metrics" aria-label="Deterministic research metrics">{result.metrics.map(metric => <div key={metric.label}><strong>{metric.value}</strong><span>{metric.label}</span>{metric.note && <small>{metric.note}</small>}</div>)}</div>}
    <div className="ask-answer__body"><div className="ask-findings"><h3>What the local rows support</h3>{result.findings.map((finding, index) => <article key={`${finding.kind}-${index}`}><span>{finding.kind}</span><p>{finding.text}</p>{finding.references.length > 0 && <div className="ask-references">{finding.references.map(reference => <a key={`${reference.domain}-${reference.record_id}-${reference.locator}`} href={referenceHref(reference)}>{reference.label}<small>{reference.locator}</small></a>)}</div>}</article>)}</div><div className="ask-limitations"><h3>Boundaries and next questions</h3><ul>{[...result.unresolved_questions, ...result.limitations].map((item, index) => <li key={index}>{item}</li>)}</ul><h4>Suggested follow-up</h4><ul>{result.suggested_followups.map(item => <li key={item}>{item}</li>)}</ul></div></div>
    <p className="ask-evidence-note">References open the actual record evidence view. No source excerpt is reproduced here, and no record has been changed.</p>
  </section>;
}
