import Link from "next/link";
import { ScopeDisclosure } from "@/components/foundation";
import { DocumentPreparationWorkbench } from "@/components/document-preparation-workbench";
import { researchApi } from "@/lib/api";

export const metadata = { title: "Prepare document · AgriIntel AI" };

export default async function DocumentPreparationPage() {
  const [catalogueResult, readinessResult, researchReadinessResult] = await Promise.allSettled([researchApi.sourceCatalogue(), researchApi.extractionReadiness(), researchApi.researchReadiness()]);
  const catalogue = catalogueResult.status === "fulfilled" ? catalogueResult.value : [];
  const readiness = readinessResult.status === "fulfilled" ? readinessResult.value : null;
  const synthetic = researchReadinessResult.status === "fulfilled" && researchReadinessResult.value.data_context === "synthetic";
  return <main id="main" tabIndex={-1} className="workspace-page content-container preparation-page">
    <div className="workspace-intro"><span className="eyebrow"><span className="eyebrow-rule" />Research workspace / document preparation</span><h1>Prepare a document for review</h1><p>Inspect bounded extraction candidates and compare them with existing claims before any import decision.</p></div>
    <ScopeDisclosure>This is a read-only preview. Candidate rows remain in temporary processing storage, are never inserted, and are not human verified.</ScopeDisclosure>
    {synthetic && <div className="synthetic-banner" role="status"><strong>SYNTHETIC DEMONSTRATION DATA</strong><span>Stored records in this isolated database are fictional.</span></div>}
    <p className="preparation-back"><Link href="/workspace/sources">← Back to source catalogue</Link></p>
    <DocumentPreparationWorkbench catalogue={catalogue} readiness={readiness} unavailable={catalogueResult.status === "rejected" || readinessResult.status === "rejected"} />
  </main>;
}
