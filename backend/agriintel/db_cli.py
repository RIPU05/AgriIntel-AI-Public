"""Local-only CLI for importing an existing review file and matching PDF."""

import argparse
from datetime import date

from .database import initialize, make_engine, session_factory
from .repository import persist_import


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("review_file")
    parser.add_argument("source_pdf")
    parser.add_argument("--source-id", required=True)
    parser.add_argument("--retrieved-on", required=True, type=date.fromisoformat)
    args = parser.parse_args()
    engine = make_engine()
    initialize(engine)
    with session_factory(engine)() as session:
        run, duplicate = persist_import(session, source_id=args.source_id,
            pdf_path=args.source_pdf, input_path=args.review_file, retrieved_on=args.retrieved_on)
        print(f"import_id={run.id} records={run.record_count} inserted={run.inserted_count} skipped={run.skipped_count} duplicate_run={duplicate}")
    engine.dispose()


if __name__ == "__main__":
    main()
