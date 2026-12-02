import { SectionHeading, ScopeDisclosure } from "@/components/foundation";

export const metadata = { title: "About" };

export default function AboutPage() {
  return <main id="main" className="simple-page content-container"><SectionHeading eyebrow="About the project" title="A research instrument for traceable agricultural claims.">AgriIntel AI is being developed as an evidence-first platform, beginning with historical district-level FPO research in India.</SectionHeading><ScopeDisclosure>This is a local development prototype, not a publicly available agricultural intelligence service.</ScopeDisclosure></main>;
}
