import { headers } from "next/headers";

export function localApiOrigin(): string {
  const url = new URL(process.env.AGRIINTEL_API_BASE_URL ?? "http://127.0.0.1:8000");
  if (url.protocol !== "http:" || !["127.0.0.1", "localhost", "[::1]"].includes(url.hostname)) {
    throw new Error("Operator API must use local loopback");
  }
  return url.origin;
}

export async function operatorHeaders(write = false): Promise<Record<string, string>> {
  const cookie = (await headers()).get("cookie") || "";
  if (!cookie.includes("agriintel_session=")) throw new Error("Operator authentication required");
  const result: Record<string, string> = { Cookie: cookie };
  if (write) {
    const response = await fetch(new URL("/api/v1/auth/session", localApiOrigin()), {
      headers: { Cookie: cookie }, cache: "no-store",
    });
    if (!response.ok) throw new Error("Operator authentication required");
    const session = await response.json() as { csrf_token: string };
    result["X-CSRF-Token"] = session.csrf_token;
  }
  return result;
}
