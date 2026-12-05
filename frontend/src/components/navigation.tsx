import { BrandLogo } from "./brand-logo";
import { PublicNavLink } from "./public-nav-link";
import { WorkspaceNavLink } from "./workspace-nav-link";

const publicItems = [
  { href: "/methodology", label: "The method" },
  { href: "/workspace/explore", label: "Evidence workspace" },
  { href: "/research-scope", label: "Research scope" },
  { href: "/about", label: "About" },
];

export function PublicHeader() {
  return (
    <header className="public-header">
      <div className="public-header__inner">
        <BrandLogo />
        <span className="header-identity">Agricultural research / India</span>
        <nav className="public-nav" aria-label="Public navigation">
          {publicItems.map(({ href, label }) => <PublicNavLink key={href} href={href}>{label}</PublicNavLink>)}
          <PublicNavLink className="header-action" href="/workspace/explore">Explore the workspace <span aria-hidden="true">↗</span></PublicNavLink>
        </nav>
        <details className="mobile-menu">
          <summary aria-label="Open navigation"><span>Menu</span><span aria-hidden="true">☰</span></summary>
          <nav aria-label="Mobile navigation">
            {publicItems.map(({ href, label }) => <PublicNavLink key={href} href={href}>{label}</PublicNavLink>)}
          </nav>
        </details>
      </div>
    </header>
  );
}

export function PublicFooter() {
  return (
    <footer className="public-footer">
      <div className="public-footer__main">
        <div><BrandLogo compact /><p>Source-backed research, with uncertainty kept visible.</p></div>
        <nav aria-label="Footer navigation">
          <PublicNavLink href="/methodology">Methodology</PublicNavLink>
          <PublicNavLink href="/research-scope">Research scope</PublicNavLink>
          <PublicNavLink href="/about">About</PublicNavLink>
          <PublicNavLink href="/workspace/explore">Workspace</PublicNavLink>
        </nav>
        <p className="footer-boundary">Historical evidence spans four scoped research domains, subject to each dataset&apos;s availability. AgriIntel AI is not a public live service, current facility directory, or automatically verified platform.</p>
      </div>
      <small>AgriIntel AI · Research prototype</small>
    </footer>
  );
}

const workspaceItems = [
  { href: "/workspace/ask", label: "Ask AgriIntel" },
  { href: "/workspace/explore", label: "Explore" },
  { href: "/workspace/crops", label: "Crop Intelligence" },
  { href: "/workspace/markets", label: "Market Intelligence" },
  { href: "/workspace/infrastructure", label: "Infrastructure Intelligence" },
  { href: "/workspace/sources", label: "Sources" },
  { href: "/workspace/review", label: "Review" },
  { href: "/workspace/reports", label: "Reports" },
];

export function WorkspaceNavigation() {
  return (
    <div className="workspace-nav-shell">
      <div className="workspace-nav-brand"><BrandLogo /><span>Research workspace / historical evidence</span></div>
      <nav className="workspace-nav" aria-label="Research workspace">
        {workspaceItems.map(({ href, label }) => <WorkspaceNavLink key={href} href={href}>{label}</WorkspaceNavLink>)}
        <form action="/auth/logout" method="post"><button type="submit">Sign out</button></form>
      </nav>
      <details className="workspace-mobile-menu">
        <summary>Sections <span aria-hidden="true">☰</span></summary>
        <nav aria-label="Mobile workspace navigation">{workspaceItems.map(({ href, label }) => <WorkspaceNavLink key={href} href={href}>{label}</WorkspaceNavLink>)}<form action="/auth/logout" method="post"><button type="submit">Sign out</button></form></nav>
      </details>
    </div>
  );
}
