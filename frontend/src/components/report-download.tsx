"use client";

import { useState } from "react";
import type { ExportReadiness, ReportQuery } from "@/lib/api";

export function ReportDownload({ query, rows, readiness }: { query: ReportQuery; rows: number; readiness: ExportReadiness | null }) {
  const [format, setFormat] = useState<"csv" | "xlsx">("xlsx");
  const [confirmed, setConfirmed] = useState(false);
  const [pending, setPending] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const allowed = Boolean(readiness?.enabled && readiness.data_context === "isolated_test_copy" && rows > 0 && rows <= readiness.max_rows);
  async function download() {
    setPending(true); setMessage(null);
    try {
      const response = await fetch("/workspace/reports/download", { method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ...query, format, confirmed: true }) });
      if (!response.ok) {
        const result = await response.json().catch(() => ({}));
        throw new Error(typeof result.error === "string" ? result.error : "The export could not be generated.");
      }
      const blob = await response.blob();
      if (!blob.size) throw new Error("The generated file was empty.");
      const name = response.headers.get("content-disposition")?.match(/filename="?([^";]+)"?/)?.[1] || `agriintel-research.${format}`;
      const url = URL.createObjectURL(blob);
      const anchor = document.createElement("a");
      anchor.href = url; anchor.download = name; anchor.click();
      window.setTimeout(() => URL.revokeObjectURL(url), 60_000);
      setMessage(`Generated ${name} from ${rows} selected research rows. Keep this local research file private.`);
      setConfirmed(false);
    } catch (error) { setMessage(error instanceof Error ? error.message : "The export could not be generated."); }
    finally { setPending(false); }
  }
  return <section className="report-export" aria-labelledby="report-export-heading"><h2 id="report-export-heading">Export selected research rows</h2>
    <p>CSV contains the filtered record and source metadata columns. XLSX adds summary, source register, evidence locator, review queue, audit history and data dictionary sheets. Neither contains original PDFs or stored source excerpts.</p>
    {!readiness ? <p className="report-export__blocked">Export readiness is unknown because the local API is unavailable.</p>
      : !allowed ? <p className="report-export__blocked">Download disabled. {readiness.prerequisites.join("; ") || (rows === 0 ? "No rows match this scope" : rows > readiness.max_rows ? `Scope exceeds the ${readiness.max_rows}-row export limit` : "Isolated test-copy requirement not met")}. Genuine source redistribution rights are unresolved.</p>
      : <><div className="report-format"><label><input type="radio" name="report-format" value="xlsx" checked={format === "xlsx"} onChange={() => { setFormat("xlsx"); setConfirmed(false); }} /> Excel research workbook (.xlsx)</label><label><input type="radio" name="report-format" value="csv" checked={format === "csv"} onChange={() => { setFormat("csv"); setConfirmed(false); }} /> CSV records (.csv)</label></div>
      {!confirmed ? <button type="button" className="review-submit" onClick={() => setConfirmed(true)}>Review export scope</button>
        : <div className="report-confirm" role="status"><strong>Confirm restricted local export</strong><p>{rows} research rows · {query.district || "all districts"} · {query.review_status?.replaceAll("_", " ") || "all statuses"} · {query.search ? `name contains “${query.search}”` : "no name search"} · {format.toUpperCase()}.</p><p>Possible duplicate rows are not unique organizations. Source rights are unresolved; do not publish this file.</p><button type="button" className="review-submit" disabled={pending} onClick={download}>{pending ? "Generating…" : "Confirm and download"}</button><button type="button" className="review-edit" onClick={() => setConfirmed(false)} disabled={pending}>Edit scope</button></div>}</>}
    {message && <p className={message.startsWith("Generated ") ? "report-message report-message--success" : "report-message"} role={message.startsWith("Generated ") ? "status" : "alert"}>{message}</p>}
  </section>;
}
