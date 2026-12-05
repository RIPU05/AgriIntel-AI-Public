import { ScopeDisclosure } from "@/components/foundation";
import { AskResearchAssistant } from "@/components/ask-research-assistant";
import { ApiError, researchApi } from "@/lib/api";

export const metadata = { title: "Ask AgriIntel" };

export default async function AskPage() {
  const [readinessResult, districtsResult, cropDistrictsResult, marketDistrictsResult, infrastructureDistrictsResult] = await Promise.allSettled([
    researchApi.researchReadiness(),
    researchApi.districts(),
    researchApi.cropDistricts(),
    researchApi.marketDistricts(),
    researchApi.infrastructureDistricts(),
  ]);
  const readiness = readinessResult.status === "fulfilled" ? readinessResult.value : null;
  const districts = Array.from(new Set([
    ...(districtsResult.status === "fulfilled" ? districtsResult.value : []),
    ...(cropDistrictsResult.status === "fulfilled" ? cropDistrictsResult.value.values : []),
    ...(marketDistrictsResult.status === "fulfilled" ? marketDistrictsResult.value.values : []),
    ...(infrastructureDistrictsResult.status === "fulfilled" ? infrastructureDistrictsResult.value.values : []),
  ])).sort();
  const unavailable = readinessResult.status === "rejected" && readinessResult.reason instanceof ApiError;
  return <main id="main" tabIndex={-1} className="workspace-page content-container ask-page">
    <div className="workspace-intro"><span className="eyebrow"><span className="eyebrow-rule" />Research workspace / bounded questions</span><h1>Ask AgriIntel</h1><p>Ask what the existing historical research domains actually contain. Deterministic read-only responses point back to source locators and disclose unavailable datasets.</p></div>
    <ScopeDisclosure>Offline research mode is active. No external model call or record change occurs. District labels retain their source-specific historical boundaries; matching names are not proof of comparability. Separate sources cannot establish current operation, market prices, cross-domain ratios or investment conclusions.</ScopeDisclosure>
    <AskResearchAssistant readiness={readiness} districts={districts} unavailable={unavailable} />
  </main>;
}
