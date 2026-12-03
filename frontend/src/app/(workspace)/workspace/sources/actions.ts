"use server";

import { headers } from "next/headers";
import { revalidatePath } from "next/cache";
import { redirect } from "next/navigation";
import { ApiError, researchApi } from "@/lib/api";

export type ImportActionState = { error: string | null };

export async function submitSourceImport(_previous: ImportActionState, data: FormData): Promise<ImportActionState> {
  const requestHeaders = await headers();
  const origin = requestHeaders.get("origin");
  const host = requestHeaders.get("host");
  let parsed: URL;
  try { parsed = new URL(origin || ""); }
  catch { return { error: "Import origin could not be confirmed." }; }
  if (parsed.protocol !== "http:" || !["127.0.0.1", "localhost", "[::1]"].includes(parsed.hostname) || parsed.host !== host) {
    return { error: "Imports require the local, same-origin workspace." };
  }
  const sourceId = data.get("source_id");
  const retrievedOn = data.get("retrieved_on");
  const pdf = data.get("source_pdf");
  const review = data.get("review_file");
  if (typeof sourceId !== "string" || !/^[a-z0-9_]{1,100}$/.test(sourceId)) return { error: "Select a registered source." };
  if (typeof retrievedOn !== "string" || !/^\d{4}-\d{2}-\d{2}$/.test(retrievedOn) || Number.isNaN(Date.parse(retrievedOn))) return { error: "Enter the actual retrieval date in YYYY-MM-DD format." };
  if (!(pdf instanceof File) || !(review instanceof File) || pdf.size < 1 || review.size < 1 || pdf.size > 20 * 1024 * 1024 || review.size > 10 * 1024 * 1024
      || !/\.pdf$/i.test(pdf.name) || !/\.(csv|xlsx)$/i.test(review.name)) {
    return { error: "Provide a PDF (maximum 20 MB) and reviewed CSV/XLSX (maximum 10 MB)." };
  }
  let readiness;
  try { readiness = await researchApi.ingestionReadiness(sourceId); }
  catch { return { error: "Ingestion readiness is unknown; no files were submitted." }; }
  if (!readiness.writes_enabled || !readiness.source_supported || readiness.data_context !== "isolated_test_copy") {
    return { error: "Ingestion is disabled here. Use an explicitly enabled isolated test copy." };
  }
  const body = new FormData();
  body.set("source_id", sourceId);
  body.set("retrieved_on", retrievedOn);
  body.set("source_pdf", pdf, pdf.name);
  body.set("review_file", review, review.name);
  let result;
  try { result = await researchApi.submitImport(body); }
  catch (cause) { return { error: cause instanceof ApiError ? cause.message : "The import could not be completed." }; }
  revalidatePath("/workspace/sources");
  revalidatePath("/workspace/explore");
  revalidatePath("/workspace/review");
  redirect(`/workspace/sources?import_run=${result.id}&reused=${result.already_imported ? "1" : "0"}`);
}
