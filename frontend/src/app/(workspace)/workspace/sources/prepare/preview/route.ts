import { NextResponse } from "next/server";
import { researchApi } from "@/lib/api";

export async function POST(request: Request) {
  try {
    const form = await request.formData();
    const sourceId = form.get("source_id");
    const document = form.get("document");
    if (typeof sourceId !== "string" || !(document instanceof File)) {
      return NextResponse.json({ detail: "Choose a registered source and document." }, { status: 400 });
    }
    const forwarded = new FormData();
    forwarded.set("source_id", sourceId);
    forwarded.set("document", document, document.name);
    return NextResponse.json(await researchApi.previewDocument(forwarded));
  } catch (error) {
    const status = error && typeof error === "object" && "status" in error && typeof error.status === "number" ? error.status : 502;
    const message = error instanceof Error ? error.message : "Document preview failed.";
    return NextResponse.json({ detail: message }, { status });
  }
}
