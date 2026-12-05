import { NextRequest, NextResponse } from "next/server";
import { localApiOrigin } from "@/lib/operator-auth";

export async function POST(request: NextRequest) {
  const host = request.headers.get("host");
  const origin = request.headers.get("origin");
  let originUrl: URL;
  try { originUrl = new URL(origin || ""); }
  catch { return new Response(null, { status: 403 }); }
  if (!host || originUrl.host !== host || originUrl.protocol !== "http:" || !["127.0.0.1", "localhost", "[::1]"].includes(originUrl.hostname)) return new Response(null, { status: 403 });
  const form = await request.formData();
  const username = form.get("username");
  const password = form.get("password");
  if (typeof username !== "string" || typeof password !== "string" || username.length > 200 || password.length > 500) {
    return NextResponse.redirect(new URL("/login?error=1", originUrl), 303);
  }
  try {
    const backend = await fetch(new URL("/api/v1/auth/login", localApiOrigin()), {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password }), cache: "no-store",
    });
    if (!backend.ok) return NextResponse.redirect(new URL("/login?error=1", originUrl), 303);
    const response = NextResponse.redirect(new URL("/workspace/ask", originUrl), 303);
    const cookie = backend.headers.get("set-cookie");
    if (!cookie) return NextResponse.redirect(new URL("/login?error=1", originUrl), 303);
    response.headers.set("set-cookie", cookie);
    response.headers.set("Cache-Control", "no-store");
    return response;
  } catch { return NextResponse.redirect(new URL("/login?error=1", originUrl), 303); }
}
