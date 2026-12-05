import { NextRequest, NextResponse } from "next/server";
import { localApiOrigin } from "@/lib/operator-auth";

export async function POST(request: NextRequest) {
  const host = request.headers.get("host");
  const origin = request.headers.get("origin");
  let originUrl: URL;
  try { originUrl = new URL(origin || ""); }
  catch { return new Response(null, { status: 403 }); }
  if (!host || originUrl.host !== host || originUrl.protocol !== "http:" || !["127.0.0.1", "localhost", "[::1]"].includes(originUrl.hostname)) return new Response(null, { status: 403 });
  const cookie = request.headers.get("cookie") || "";
  if (!cookie.includes("agriintel_session=")) return new Response(null, { status: 401 });
  try {
    const session = await fetch(new URL("/api/v1/auth/session", localApiOrigin()), {
      headers: { Cookie: cookie }, cache: "no-store",
    });
    if (!session.ok) return new Response(null, { status: 401 });
    const { csrf_token } = await session.json() as { csrf_token: string };
    const backend = await fetch(new URL("/api/v1/auth/logout", localApiOrigin()), {
      method: "POST", headers: { Cookie: cookie, "X-CSRF-Token": csrf_token }, cache: "no-store",
    });
    if (!backend.ok) return new Response(null, { status: backend.status });
    const response = NextResponse.redirect(new URL("/", originUrl), 303);
    const expired = backend.headers.get("set-cookie");
    if (expired) response.headers.set("set-cookie", expired);
    response.headers.set("Cache-Control", "no-store");
    return response;
  } catch { return new Response(null, { status: 503 }); }
}
