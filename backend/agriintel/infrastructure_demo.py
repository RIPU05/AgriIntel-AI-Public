"""Create the ignored fictional infrastructure demonstration database."""

from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from .database import initialize, make_engine, session_factory
from .infrastructure.cold_chain_projects import parse_cold_chain_projects_fixture
from .infrastructure.cold_storage_statistics import parse_cold_storage_statistics_fixture
from .infrastructure.warehouse_directory import parse_warehouse_directory_fixture
from .infrastructure_migration import upgrade_infrastructure_schema
from .infrastructure_persistence import persist_infrastructure_candidates


def demo_results():
    warehouse = parse_warehouse_directory_fixture("1|Fictional North|Synthetic Depot A|Excluded Person|000|excluded@example.invalid\n2|Fictional South|Synthetic Depot B|Excluded Person|000|excluded@example.invalid\n3|Fictional North|Synthetic Depot C|Excluded Person|000|excluded@example.invalid\n4||Synthetic Depot D|Excluded Person|000|excluded@example.invalid").model_copy(update={"source_id": "synthetic_warehouse_directory", "source_sha256": "synthetic-warehouse-v1"})
    warehouse = warehouse.model_copy(update={"candidates": [row.model_copy(update={"source_id": warehouse.source_id, "source_sha256": warehouse.source_sha256}) for row in warehouse.candidates]})
    cold = parse_cold_storage_statistics_fixture("measure|category|value|unit|category_level|reference_period|district\nfacility_count|all|0|stores|state|2013-14|\nstorage_capacity|all|123456.7500|metric tonne|state|2013-14|\ncapacity_utilization|all|78|percent|state|2013-14|\ncapacity_utilization|temperature controlled|57|percent|state|2013-14|\nfacility_count|public lease|95|stores|state|2014-15|\nstorage_capacity|all|-|metric tonne|state|2014-15|").model_copy(update={"source_id": "synthetic_cold_storage_statistics", "source_sha256": "synthetic-cold-storage-v1"})
    cold = cold.model_copy(update={"candidates": [row.model_copy(update={"source_id": cold.source_id, "source_sha256": cold.source_sha256}) for row in cold.candidates]})
    projects = parse_cold_chain_projects_fixture("row_number|project_name|project_id|district|state|category|project_cost|revised_grant|status\n1|Fictional Packhouse|SYN-P-001|Fictional North|Rajasthan|integrated cold chain|12.5000|4.2500|Completed\n2|Fictional Storage Hub|SYN-P-002|Fictional South|Rajasthan|integrated cold chain|8.7500|3.1250|Under Implementation\n3|Fictional Value Chain||Fictional East|Rajasthan|value addition|-|-|Not reported").model_copy(update={"source_id": "synthetic_cold_chain_projects", "source_sha256": "synthetic-projects-v1"})
    projects = projects.model_copy(update={"candidates": [row.model_copy(update={"source_id": projects.source_id, "source_sha256": projects.source_sha256}) for row in projects.candidates]})
    return [warehouse, cold, projects]


def generate_demo_database(path: str | Path) -> dict[str, int]:
    target = Path(path).resolve()
    if target.name != "agriintel-infrastructure-12d4d-demo.sqlite3":
        raise ValueError("Synthetic demonstration output must use the dedicated database filename")
    if target.exists():
        raise FileExistsError("Synthetic demonstration database already exists")
    target.parent.mkdir(parents=True, exist_ok=True)
    engine = make_engine(f"sqlite:///{target.as_posix()}")
    initialize(engine)
    upgrade_infrastructure_schema(engine, authorize_test_use=True)
    results = demo_results()
    with session_factory(engine)() as session:
        for result in results:
            persist_infrastructure_candidates(session, result=result, retrieved_on=date(2026, 12, 4), authorize_persistence=True, authorize_source_use=True)
    engine.dispose()
    return {"warehouses": len(results[0].candidates), "cold_storage": len(results[1].candidates), "projects": len(results[2].candidates), "total": sum(len(result.candidates) for result in results)}


def main() -> None:
    parser = argparse.ArgumentParser(description="Create the ignored synthetic infrastructure demonstration database")
    parser.add_argument("--database", required=True, help="Explicit ignored output SQLite path")
    args = parser.parse_args()
    print(generate_demo_database(args.database))


if __name__ == "__main__":
    main()
