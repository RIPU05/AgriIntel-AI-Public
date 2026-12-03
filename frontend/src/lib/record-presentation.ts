import type { FpoRecord, Source } from "@/lib/api";

export function recordName(record: FpoRecord): string {
  return record.normalized_fpo_name || record.raw_fpo_name || "Name not reported";
}

export function reported(value: string | null | undefined, missing = "Not reported"): string {
  return value === null || value === undefined || value.trim() === "" ? missing : value;
}

export function dateLabel(iso: string | null): string {
  if (!iso) return "Not reported";
  const date = new Date(`${iso}T00:00:00Z`);
  if (Number.isNaN(date.getTime())) return iso;
  return new Intl.DateTimeFormat("en-IN", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" }).format(date);
}

export function registrationDate(record: FpoRecord): string {
  if (record.normalized_registration_date) return dateLabel(record.normalized_registration_date);
  return record.raw_registration_date ? "Unparsed — needs review" : "Not reported in source row";
}

export function sourceFormat(source: Source): string {
  try { return new URL(source.original_url).pathname.toLowerCase().endsWith(".pdf") ? "PDF (original URL)" : "Not specified by API"; }
  catch { return "Not specified by API"; }
}
