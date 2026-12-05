"""Create the existing fictional four-domain fixture in one ignored local database."""

from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / "data" / "local"
OUTPUT = LOCAL / "agriintel-competition-demo.sqlite3"
EXPECTED = {
    "fpo_records": 1,
    "crop_statistics": 16,
    "market_arrivals": 238,
    "infrastructure_warehouses": 4,
    "infrastructure_cold_storage_statistics": 6,
    "infrastructure_projects": 3,
}


def verify_demo(path: Path) -> dict[str, int]:
    with sqlite3.connect(f"file:{path.as_posix()}?mode=ro", uri=True) as connection:
        counts = {table: connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
                  for table in EXPECTED}
        sources = connection.execute("SELECT id, publisher, original_url FROM sources").fetchall()
    if counts != EXPECTED or sum(counts.values()) != 268:
        raise RuntimeError(f"Synthetic fixture counts differ from the reviewed baseline: {counts}")
    if not sources or any(not source_id.startswith("synthetic") or
                          not urlparse(url).hostname or
                          not urlparse(url).hostname.endswith(".invalid") or
                          not any(label in publisher.lower() for label in ("fictional", "synthetic"))
                          for source_id, publisher, url in sources):
        raise RuntimeError("Synthetic fixture source provenance is not wholly fictional")
    return counts


def main() -> None:
    if LOCAL.is_symlink() or OUTPUT.is_symlink() or OUTPUT.exists():
        raise SystemExit(f"Refusing to overwrite or follow an existing demo target: {OUTPUT}")
    LOCAL.mkdir(parents=True, exist_ok=True)
    if not LOCAL.resolve().is_relative_to(ROOT.resolve()):
        raise SystemExit("Demo target is outside the ignored local-data directory")
    sys.path[:0] = [str(ROOT / "backend"), str(ROOT / "tests")]
    from test_research_integration import _populate_four_domain

    _populate_four_domain(OUTPUT)
    counts = verify_demo(OUTPUT)
    print(json.dumps({"path": str(OUTPUT.relative_to(ROOT)), "counts": counts,
                      "total": sum(counts.values()), "context": "SYNTHETIC DEMONSTRATION DATA"}, sort_keys=True))


if __name__ == "__main__":
    main()
