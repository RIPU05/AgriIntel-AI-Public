"""Explicit local crop schema upgrade; never run automatically."""

import argparse
from pathlib import Path

from .database import make_engine, upgrade_crop_schema


def main():
    parser = argparse.ArgumentParser(description="Install crop_statistics on an existing SQLite target")
    parser.add_argument("--database", required=True, help="Existing SQLite database file; no default is used")
    args = parser.parse_args()
    database = Path(args.database).resolve()
    if not database.is_file():
        parser.error(f"database target does not exist: {database}")
    engine = make_engine(f"sqlite:///{database.as_posix()}")
    try:
        backup = upgrade_crop_schema(engine)
        print(f"crop_schema={'upgraded' if backup else 'current'} backup={backup or 'none'}")
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
