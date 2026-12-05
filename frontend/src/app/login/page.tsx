import { PublicHeader } from "@/components/navigation";
import "../(workspace)/workspace/workspace-live.css";

export const metadata = { title: "Operator sign in" };

export default async function LoginPage({ searchParams }: { searchParams: Promise<{ error?: string }> }) {
  const params = await searchParams;
  return <div><a className="skip-link" href="#main">Skip to main content</a><PublicHeader /><main id="main" tabIndex={-1} className="workspace-page content-container"><div className="workspace-intro"><span className="eyebrow">Research workspace / access</span><h1>Operator sign in</h1><p>Restricted local research workflows require an authorized operator. Authentication does not enable source use, imports, exports, review writes or external AI.</p></div><form action="/auth/login" method="post" className="report-filters"><label className="field">Operator ID<input name="username" autoComplete="username" required maxLength={200} /></label><label className="field">Password<input name="password" type="password" autoComplete="current-password" required maxLength={500} /></label><button className="filter-submit" type="submit">Sign in</button></form>{params.error && <p role="alert">Sign in failed. Check your credentials or try again later.</p>}</main></div>;
}
