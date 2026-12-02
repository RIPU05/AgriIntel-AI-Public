"""Explicit local schema upgrade; creates a timestamped SQLite backup."""

from .database import make_engine, upgrade_review_schema


def main():
    engine = make_engine()
    try:
        backup = upgrade_review_schema(engine)
        print(f"review_schema={'upgraded' if backup else 'current'} backup={backup or 'none'}")
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
