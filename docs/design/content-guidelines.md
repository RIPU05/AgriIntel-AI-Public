# Interface content and microcopy

**Voice:** precise, direct and modest about evidence. Use the vocabulary in the research method: source, record, raw value, normalized value, review decision, historical, extracted, needs review, human verified and rejected. Prefer a specific next step to a reassuring slogan. All examples below are **proposed UI copy**, not a record of user testing or a claim that the frontend exists.

| Situation | Proposed copy | Why it is safe |
| --- | --- | --- |
| Homepage positioning | “District-level agricultural research you can trace to the source.” Subline: “Start with historical FPO records. Inspect each claim's evidence and review status before using it.” | Product direction is broad; current domain limit is stated immediately. |
| Workspace introduction | “Explore historical FPO records” / “Filter by district, name or review status.” | No generic welcome or implied cross-domain data. |
| Historical-data warning | “This source is a historical listing. It does not establish whether an organisation operates today.” | Separates registration/listing from current status. |
| Missing date | “Registration date not reported in this row.” | Does not turn missing into zero. |
| Unparsed date | “The source prints ‘[raw value]’. No normalized date is available; review the original evidence.” | Preserves raw value; avoids silently guessing an `Okt` date. |
| Unresolved record | “Needs review: [specific review reason].” | Reason, not a vague colored badge. |
| Source reference | “[Publisher], [title]. PDF page [page], row [row]. Retrieved [date].” | Source identity and locator precede hash details. |
| Duplicate candidate | “Possible duplicate or conflicting claim. Compare both records; neither has been merged.” | Candidate flag is not a verdict. |
| Failed import: hash | “The PDF does not match this registered source's fingerprint. Check the selected source and original file; no records were imported.” | Explains action and transaction outcome without exposing local paths. |
| Failed import: format | “The review file needs the required columns: page_number, row_number, state, district, fpo_name, registration_date.” | Actionable; field list matches current importer. |
| Successful import | “Import recorded: [record_count] rows; [inserted_count] new, [skipped_count] already present.” | Counts come from the actual import response, not hardcoded sample data. |
| Unavailable workspace export | “Workspace export is not available yet. The local CLI can create a provenance-preserving XLSX file.” | Does not offer a fake download. |
| Review readiness | “Review decisions are unavailable for this database until the explicit schema upgrade is completed.” | Maps to current 503; no UI readiness signal exists yet. |
| Authentication restriction | “Reviewer names are self-reported in this local version; they are not authenticated identities.” | Prevents false audit assurance. |
| Loading | “Loading records…” / “Loading evidence…” | Announces the actual task; no animated AI persona. |
| Empty results | “No records match these filters. Clear a filter or search another name.” | Does not assert no FPOs exist. |
| Empty review queue | “No extracted or needs-review records match these filters.” | Describes query scope, not universal verification completion. |
| Approval blocked | “This claim cannot be approved while a duplicate candidate or required evidence remains unresolved.” | Names safeguard; never recommends retrying unchanged. |

## Writing rules

1. Distinguish **source publication date**, **retrieval date**, **row registration date**, and **unknown reference/list-as-of period** in labels and help text. Never shorten all of them to “Date.”
2. Use “human verified” only after a valid explicit review event. “Extracted” means captured from a source, not checked by a human.
3. For errors, say what failed, whether anything was saved, and the next safe action. Do not echo private server paths, credentials or raw uploads into a toast.
4. Use sentence case and action verbs: “Inspect evidence,” “Clear filters,” “Import reviewed file,” “Request review.” Avoid “Unlock insights,” “AI magic,” and overly friendly empty-state jokes.
5. Use real source-backed examples only where publication is permitted; otherwise use an abstract diagram clearly labelled as illustrative. No fabricated testimonials, customer counts, national coverage claims or invented agricultural statistics.
6. Where a label must be short, preserve a nearby definition accessible by keyboard and screen reader. Do not make tooltip hover the only explanation.
