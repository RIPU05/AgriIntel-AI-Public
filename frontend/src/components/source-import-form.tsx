"use client";

import { useActionState, useState, type FormEvent } from "react";
import { submitSourceImport, type ImportActionState } from "@/app/(workspace)/workspace/sources/actions";
import type { CatalogSource } from "@/lib/api";

export function SourceImportForm({ source }: { source: CatalogSource }) {
  const [state, action, pending] = useActionState<ImportActionState, FormData>(submitSourceImport, { error: null });
  const [pdfName, setPdfName] = useState("");
  const [reviewName, setReviewName] = useState("");
  const [date, setDate] = useState("");
  const [confirmed, setConfirmed] = useState(false);
  function submit(event: FormEvent<HTMLFormElement>) {
    if (confirmed) return;
    event.preventDefault();
    if (!pdfName || !reviewName || !date) return;
    setConfirmed(true);
  }
  return <section className="source-import" aria-labelledby="source-import-heading"><h5 id="source-import-heading">Import reviewed source rows</h5>
    <p>Isolated test copy only. Upload the matching SFAC PDF and a separately reviewed CSV/XLSX. This does not fetch a URL or run automatic PDF extraction.</p>
    <form action={action} onSubmit={submit} onInput={() => setConfirmed(false)}>
      <input type="hidden" name="source_id" value={source.id} />
      <label>Original source PDF<input type="file" name="source_pdf" accept=".pdf,application/pdf" required onChange={event => setPdfName(event.target.files?.[0]?.name || "")} /></label>
      <label>Reviewed row file (CSV or XLSX)<input type="file" name="review_file" accept=".csv,.xlsx,text/csv,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" required onChange={event => setReviewName(event.target.files?.[0]?.name || "")} /></label>
      <label>Actual source retrieval date<input type="date" name="retrieved_on" value={date} onChange={event => setDate(event.target.value)} required /></label>
      {!confirmed ? <button className="review-submit" type="submit">Review proposed import</button>
      : <div className="review-confirm" role="status"><strong>Confirm isolated import</strong><p>Source: {source.title}</p><p>PDF: {pdfName}. Reviewed rows: {reviewName}. Retrieved: {date}.</p><p>The API will verify the registered PDF fingerprint, validate the row file, then add new claims or mark duplicates. Existing source evidence remains stored.</p><button className="review-submit" type="submit" disabled={pending}>{pending ? "Importing…" : "Confirm and import"}</button><button className="review-edit" type="button" onClick={() => setConfirmed(false)}>Edit selection</button></div>}
      {state.error && <p className="review-error" role="alert">{state.error}</p>}
    </form>
  </section>;
}
