import { PublicHeader, WorkspaceNavigation } from "@/components/navigation";
import "./workspace-live.css";

export default function WorkspaceLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <div className="workspace-shell"><a className="skip-link" href="#main">Skip to main content</a><PublicHeader /><WorkspaceNavigation />{children}</div>;
}
