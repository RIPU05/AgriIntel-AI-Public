import { NextRequest, NextResponse } from "next/server";

export async function proxy(request: NextRequest) {
  if (!["127.0.0.1", "localhost", "[::1]"].includes(request.nextUrl.hostname)) {
    return new Response(null, { status: 403 });
  }
  const cookie = request.headers.get("cookie") || "";
  if (cookie.includes("agriintel_session=")) {
    try {
      const api = new URL(process.env.AGRIINTEL_API_BASE_URL ?? "http://127.0.0.1:8000");
      if (api.protocol === "http:" && ["127.0.0.1", "localhost", "[::1]"].includes(api.hostname)) {
        const response = await fetch(new URL("/api/v1/auth/session", api), {
          headers: { Cookie: cookie }, cache: "no-store", signal: AbortSignal.timeout(3000),
        });
        if (response.ok) {
          const next = NextResponse.next();
          next.headers.set("Cache-Control", "private, no-store");
          return next;
        }
      }
    } catch { /* Fail closed. */ }
  }
  if (request.method !== "GET" && request.method !== "HEAD") {
    return NextResponse.json({ error: "Operator authentication required" }, { status: 401 });
  }
  const redirect = NextResponse.redirect(new URL("/login", request.url));
  redirect.headers.set("Cache-Control", "no-store");
  return redirect;
}

export const config = { matcher: ["/workspace/:path*"] };
