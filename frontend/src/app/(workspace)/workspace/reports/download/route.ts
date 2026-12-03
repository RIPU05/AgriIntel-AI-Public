import { NextRequest, NextResponse } from "next/server";
import { ApiError, researchApi, type ReportQuery, type ReviewStatus } from "@/lib/api";

export async function POST(request: NextRequest) {
  const origin = request.headers.get("origin");
  const host = request.headers.get("host");
  let parsedOrigin: URL;
  try { parsedOrigin = new URL(origin || ""); }
  catch { return NextResponse.json({ error: "Export origin could not be confirmed." }, { status: 403 }); }
  if (parsedOrigin.protocol !== "http:" || !["127.0.0.1", "localhost", "[::1]"].includes(parsedOrigin.hostname) || parsedOrigin.host !== host) {
    return NextResponse.json({ error: "Exports require the local, same-origin workspace." }, { status: 403 });
  }
  const raw: unknown = await request.json().catch(() => null);
  if (!raw || typeof raw !== "object" || Array.isArray(raw)) return NextResponse.json({ error: "Invalid export request." }, { status: 400 });
  const body = raw as Record<string, unknown>;
  if (Object.keys(body).some(key => !["format", "confirmed", "district", "review_status", "search"].includes(key))
      || !["csv", "xlsx"].includes(String(body.format)) || body.confirmed !== true
      || (body.district !== undefined && (typeof body.district !== "string" || body.district.length > 200))
      || (body.search !== undefined && (typeof body.search !== "string" || body.search.length > 200))
      || (body.review_status !== undefined && !["extracted", "needs_review", "human_verified", "rejected"].includes(String(body.review_status)))) {
    return NextResponse.json({ error: "Invalid or unconfirmed export scope." }, { status: 400 });
  }
  let readiness;
  try { readiness = await researchApi.exportReadiness(); }
  catch { return NextResponse.json({ error: "Export readiness is unknown; no file was generated." }, { status: 503 }); }
  if (!readiness.enabled || readiness.data_context !== "isolated_test_copy") {
    return NextResponse.json({ error: "Local exports are disabled for this database." }, { status: 503 });
  }
  const query: ReportQuery = {
    ...(body.district ? { district: body.district as string } : {}),
    ...(body.search ? { search: body.search as string } : {}),
    ...(body.review_status ? { review_status: body.review_status as ReviewStatus } : {}),
  };
  try {
    const response = await researchApi.downloadReport({ ...query, format: body.format as "csv" | "xlsx", confirmed: true });
    return new Response(response.body, { status: 200, headers: {
      "Content-Type": response.headers.get("content-type") || "application/octet-stream",
      "Content-Disposition": response.headers.get("content-disposition") || "attachment; filename=agriintel-research-export",
      "Cache-Control": "no-store",
      "X-Content-Type-Options": "nosniff",
    } });
  } catch (cause) {
    return NextResponse.json({ error: cause instanceof ApiError ? cause.message : "Could not generate the local export." }, { status: cause instanceof ApiError && cause.status >= 400 ? cause.status : 503 });
  }
}
