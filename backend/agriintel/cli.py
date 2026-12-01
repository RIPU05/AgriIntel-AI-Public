"""Run a local FPO import and provenance-preserving XLSX export."""

import argparse
from collections import Counter

from .imports import SOURCES, check_source_file, export_xlsx, import_fpos


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", help="Manually transcribed CSV or XLSX")
    parser.add_argument("output", help="Output XLSX path")
    parser.add_argument("--source-id", choices=SOURCES, required=True)
    parser.add_argument("--source-file", required=True, help="Original PDF matching the source registry SHA-256")
    parser.add_argument("--retrieved-on", required=True, help="YYYY-MM-DD")
    args = parser.parse_args()
    check_source_file(args.source_file, source_id=args.source_id)
    records = import_fpos(args.input, source_id=args.source_id, retrieved_on=args.retrieved_on)
    export_xlsx(records, args.output)
    print(f"records={len(records)} statuses={dict(Counter(r.status for r in records))}")
    print(f"districts={sorted({r.district for r in records if r.district})}")
    print(f"registration_years={sorted({r.registration_date[:4] for r in records if r.registration_date})}")
    print(f"export={args.output}")


if __name__ == "__main__":
    main()
