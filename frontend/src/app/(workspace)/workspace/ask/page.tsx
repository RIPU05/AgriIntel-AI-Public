import { ScopeDisclosure } from "@/components/foundation";
import { AskResearchAssistant } from "@/components/ask-research-assistant";
import { ApiError, researchApi } from "@/lib/api";

export const metadata = { title: "Ask AgriIntel" };

export default async function AskPage() {
  const [readinessResult, districtsResult] = await Promise.allSettled([
    researchApi.researchReadiness(),
    researchApi.districts(),
  ]);
  const readiness = readinessResult.status === "fulfilled" ? readinessResult.value : null;
  const districts = districtsResult.status === "fulfilled" ? districtsResult.value : [];
  const unavailable = readinessResult.status === "rejected" && readinessResult.reason instanceof ApiError;
  return <main id="main" className="workspace-page content-container ask-page">
    <div className="workspace-intro"><span className="eyebrow"><span className="eyebrow-rule" />Research workspace / bounded questions</span><h1>Ask AgriIntel</h1><p>Ask about the historical FPO rows this workspace can actually support. The answer starts with a deterministic database calculation, then points back to the source locator.</p></div>
    <ScopeDisclosure>Offline research mode is active. This assistant does not make an external model call, alter records, or answer questions about crop production, market prices, infrastructure or current operation.</ScopeDisclosure>
    <AskResearchAssistant readiness={readiness} districts={districts} unavailable={unavailable} />
  </main>;
}
