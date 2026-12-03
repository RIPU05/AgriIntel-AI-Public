import { NextRequest, NextResponse } from "next/server";
import { ApiError, researchApi } from "@/lib/api";

export async function POST(request: NextRequest, { params }: { params: Promise<{ recordId: string }> }) {
  const origin = request.headers.get("origin");
  const host = request.headers.get("host");
  let parsedOrigin: URL;
  try { parsedOrigin = new URL(origin || ""); }
  catch { return NextResponse.json({ error: "Analysis origin could not be confirmed." }, { status: 403 }); }
  if (parsedOrigin.protocol !== "http:" || !["127.0.0.1", "localhost", "[::1]"].includes(parsedOrigin.hostname) || parsedOrigin.host !== host) {
    return NextResponse.json({ error: "AI analysis requires the local, same-origin workspace." }, { status: 403 });
  }
  const id = Number((await params).recordId);
  if (!Number.isSafeInteger(id) || id < 1) return NextResponse.json({ error: "Invalid record identifier." }, { status: 400 });
  const raw: unknown = await request.json().catch(() => null);
  if (!raw || typeof raw !== "object" || Array.isArray(raw)) return NextResponse.json({ error: "Invalid analysis request." }, { status: 400 });
  const body = raw as Record<string, unknown>;
  if (Object.keys(body).some(key => key !== "question") || typeof body.question !== "string"
      || body.question.trim().length < 1 || body.question.length > 200) {
    return NextResponse.json({ error: "Enter a question of up to 200 characters." }, { status: 400 });
  }
  try {
    const readiness = await researchApi.aiReadiness();
    if (!readiness.enabled || readiness.data_context !== "synthetic_fixture") {
      return NextResponse.json({ error: "AI analysis is not enabled for this research data." }, { status: 503 });
    }
    const result = await researchApi.analyzeEvidence(id, body.question.trim());
    return NextResponse.json(result, { headers: { "Cache-Control": "no-store" } });
  } catch (cause) {
    return NextResponse.json({ error: cause instanceof ApiError ? cause.message : "Analysis could not be completed." },
      { status: cause instanceof ApiError && cause.status >= 400 ? cause.status : 503 });
  }
}
