import type { ReactNode } from "react";
import Link from "next/link";
import { ArrowUpRight, CircleAlert, FileSearch, Search } from "lucide-react";
import type { ReviewStatus } from "@/lib/api";

export function ActionLink({ href, children, secondary = false }: { href: string; children: ReactNode; secondary?: boolean }) {
  return <Link href={href} className={secondary ? "action action--secondary" : "action action--primary"}>{children}<ArrowUpRight aria-hidden="true" size={17} strokeWidth={1.8} /></Link>;
}

export function SectionHeading({ eyebrow, title, children }: { eyebrow: string; title: string; children?: ReactNode }) {
  return <div className="section-heading"><span className="section-heading__eyebrow">{eyebrow}</span><h2>{title}</h2>{children && <p>{children}</p>}</div>;
}

export function ScopeDisclosure({ children }: { children: ReactNode }) {
  return <aside className="scope-disclosure"><CircleAlert aria-hidden="true" size={18} strokeWidth={1.8} /><p>{children}</p></aside>;
}

export function StatusIndicator({ status }: { status: ReviewStatus }) {
  const labels: Record<ReviewStatus, string> = { extracted: "Extracted · not verified", needs_review: "Needs review", human_verified: "Human verified", rejected: "Rejected" };
  return <span className={`status-indicator status-indicator--${status}`}><span aria-hidden="true" className="status-indicator__shape" />{labels[status]}</span>;
}

export function SearchInput({ label = "Search records", name = "search", disabled = false, defaultValue = "", placeholder = "Search historical FPO records" }: { label?: string; name?: string; disabled?: boolean; defaultValue?: string; placeholder?: string }) {
  return <label className="field"><span>{label}</span><span className="search-control"><Search aria-hidden="true" size={18} /><input type="search" name={name} disabled={disabled} defaultValue={defaultValue} placeholder={placeholder} maxLength={200} /></span></label>;
}

export function FilterSelect({ label, name, options, disabled = false, defaultValue = "" }: { label: string; name: string; options: { value: string; label: string }[]; disabled?: boolean; defaultValue?: string }) {
  return <label className="field"><span>{label}</span><select name={name} disabled={disabled} defaultValue={defaultValue}>{options.map(option => <option key={option.value} value={option.value}>{option.label}</option>)}</select></label>;
}

export function DataTable({ columns, children }: { columns: string[]; children?: ReactNode }) {
  return <div className="data-table-scroll"><table className="data-table"><thead><tr>{columns.map(column => <th key={column} scope="col">{column}</th>)}</tr></thead><tbody>{children}</tbody></table></div>;
}

export function EvidencePanel({ children }: { children: ReactNode }) {
  return <section className="evidence-panel" aria-labelledby="evidence-heading"><div className="panel-bar"><FileSearch aria-hidden="true" size={18} /><h2 id="evidence-heading">Evidence inspector</h2></div><div className="evidence-panel__body">{children}</div></section>;
}

export function EmptyState({ title, children }: { title: string; children: ReactNode }) {
  return <div className="state-message"><FileSearch aria-hidden="true" size={27} strokeWidth={1.4} /><h3>{title}</h3><p>{children}</p></div>;
}

export function ErrorState({ title, children }: { title: string; children: ReactNode }) {
  return <div className="state-message state-message--error" role="alert"><CircleAlert aria-hidden="true" size={27} strokeWidth={1.4} /><h3>{title}</h3><p>{children}</p></div>;
}

export function LoadingState({ label = "Loading research records" }: { label?: string }) {
  return <div className="loading-state" role="status" aria-live="polite"><span className="loading-state__pulse" aria-hidden="true" />{label}</div>;
}
