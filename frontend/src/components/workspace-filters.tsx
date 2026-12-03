import Link from "next/link";
import { FilterSelect, SearchInput } from "@/components/foundation";
import type { WorkspaceQuery } from "@/lib/workspace-query";

const statuses = [
  { value: "", label: "All review states" },
  { value: "extracted", label: "Extracted · not verified" },
  { value: "needs_review", label: "Needs review" },
  { value: "human_verified", label: "Human verified" },
  { value: "rejected", label: "Rejected" },
];

export function WorkspaceFilters({ query, districts, districtsUnavailable = false }: { query: WorkspaceQuery; districts: string[]; districtsUnavailable?: boolean }) {
  const available = [...new Set([...(query.district ? [query.district] : []), ...districts])];
  return <div className="workspace-filter-wrap">
    <form className="workspace-filters workspace-filters--live" method="get" action="/workspace/explore" role="search">
      <SearchInput label="Search normalized FPO name" defaultValue={query.search} placeholder="Search a producer organization" />
      <FilterSelect label="District" name="district" defaultValue={query.district} options={[{ value: "", label: "All districts" }, ...available.map(district => ({ value: district, label: district }))]} />
      <FilterSelect label="Review status" name="review_status" defaultValue={query.review_status} options={statuses} />
      <button className="filter-submit" type="submit">Apply filters</button>
      <Link className="filter-clear" href="/workspace/explore">Clear filters</Link>
    </form>
    <p className="filter-help">Search covers the research-normalized FPO name only. District and status narrow the returned records.{districtsUnavailable && " District options are temporarily unavailable; retry to refresh them."}</p>
  </div>;
}
