"""Extract a conservative SFAC review sample before the existing import CLI."""

import argparse

from .pdf_extract import extract_pdf, write_review_csv


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source_pdf")
    parser.add_argument("review_csv")
    parser.add_argument("--rows", required=True, help="Comma-separated PDF S. No. values to sample")
    args = parser.parse_args()
    selected = {int(value) for value in args.rows.split(",")}
    candidates = extract_pdf(args.source_pdf, source_id="sfac_rajasthan_old_programmes")
    available = {candidate.row_number for candidate in candidates}
    if selected - available:
        parser.error(f"Rows absent from PDF: {sorted(selected - available)}")
    sample = [candidate for candidate in candidates if candidate.row_number in selected]
    write_review_csv(sample, args.review_csv)
    print(f"numbered_rows={len(candidates)} selected={len(sample)} extraction_issues={sum(bool(c.issues) for c in sample)}")
    print(f"pages={sorted({candidate.page_number for candidate in sample})}")
    print(f"review_csv={args.review_csv}")


if __name__ == "__main__":
    main()
