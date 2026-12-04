# Crop production data dictionary

| Field | Type | Meaning |
|---|---|---|
| `candidate_id` | string | Stable source/table/page/row/column candidate identifier. |
| `source_id` | string | Registered logical source identifier. |
| `source_sha256` | string | Fingerprint of the exact local source file. |
| `reference_period` | string | Published period, `2022-23`. |
| `state` | string | Source state label, `Rajasthan`. |
| `original_district_name` | string | District label exactly as extracted, including `RAJ. STATE` for the published aggregate. |
| `normalized_district_name` | string | Conservative whitespace-normalized district label; no administrative mapping. |
| `original_crop_name` | string | Source column label. Rice, Jowar, Bajra, Maize and Small Millets are individual crops; `TOTAL` is a combined source category. |
| `normalized_crop_name` | string | Stable lower snake-case comparison label; `total` is never treated as an individual crop. |
| `season` | enum | `KHARIF`, taken from the source section heading. |
| `statistical_measure` | enum | `production`; not area or yield. |
| `original_numeric_value` | string/null | Source numeric text, retaining punctuation or missing marker. |
| `parsed_numeric_value` | Decimal/null | Parsed value; null means unresolved, never zero by inference. |
| `original_unit` | string/null | Source unit `M.T.`. |
| `normalized_unit` | string/null | Comparison label `metric_tonne`; no conversion. |
| `physical_pdf_page` | integer | One-based PDF page, 105. |
| `printed_page` | integer/null | Printed source page, 57. |
| `table_identifier` | string | `table_8_kharif_cereal`. |
| `table_title` | string | Source section title. |
| `row_locator` | string | Human-readable page/row evidence locator. |
| `column_locator` | string | Table column evidence locator. |
| `row_type` | enum | `district` or `state_total`. |
| `extraction_warnings` | list[string] | Non-fatal parse warnings, including unresolved markers. |
| `quality_issues` | list[string] | Review issues; not silently corrected. |

Aggregate checks retain extracted district sum, published state total, difference and a match/discrepancy status. A matching aggregate is a consistency check, not independent evidence of correctness.
