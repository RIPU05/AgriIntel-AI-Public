import { NextResponse } from "next/server";
import { ApiError, researchApi } from "@/lib/api";

export async function POST(request: Request) {
  let body: unknown;
  try { body = await request.json(); }
  catch { return NextResponse.json({ error: "The research question payload was not valid JSON." }, { status: 400 }); }
  try {
    const result = await researchApi.researchQuery(body as { question: string; district?: string; search?: string; review_status?: "extracted" | "needs_review" | "human_verified" | "rejected"; limit?: number });
    return NextResponse.json(result);
  } catch (error) {
    const status = error instanceof ApiError && error.status >= 400 && error.status < 500 ? error.status : 502;
    return NextResponse.json({ error: error instanceof ApiError ? error.message : "The bounded research operation failed." }, { status });
  }
}
