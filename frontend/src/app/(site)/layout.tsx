import { PublicFooter, PublicHeader } from "@/components/navigation";
import "./research-pages.css";

export default function SiteLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <><a className="skip-link" href="#main">Skip to main content</a><PublicHeader />{children}<PublicFooter /></>;
}
