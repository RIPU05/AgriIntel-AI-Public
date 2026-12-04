"""Explicit local crop schema upgrade; never run automatically."""

from .database import make_engine, upgrade_crop_schema


def main():
    engine = make_engine()
    try:
        backup = upgrade_crop_schema(engine)
        print(f"crop_schema={'upgraded' if backup else 'current'} backup={backup or 'none'}")
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
