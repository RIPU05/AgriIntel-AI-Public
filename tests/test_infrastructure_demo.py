from agriintel.infrastructure_demo import generate_demo_database
from agriintel.database import make_engine, session_factory
from agriintel import models
from sqlalchemy import func, select


def test_demo_database_is_reproducible_and_has_three_separate_categories(tmp_path):
    path = tmp_path / "agriintel-infrastructure-12d4d-demo.sqlite3"
    assert generate_demo_database(path) == {"warehouses": 4, "cold_storage": 6, "projects": 3, "total": 13}
    engine = make_engine(f"sqlite:///{path.as_posix()}")
    with session_factory(engine)() as session:
        assert session.scalar(select(func.count()).select_from(models.InfrastructureWarehouse)) == 4
        assert session.scalar(select(func.count()).select_from(models.InfrastructureColdStorageStatistic)) == 6
        assert session.scalar(select(func.count()).select_from(models.InfrastructureProject)) == 3
        assert session.scalar(select(models.InfrastructureColdStorageStatistic.parsed_decimal_text).where(models.InfrastructureColdStorageStatistic.original_numeric_value == "0")) == "0"
        assert session.scalar(select(models.InfrastructureColdStorageStatistic.parsed_decimal_text).where(models.InfrastructureColdStorageStatistic.original_numeric_value == "-")) is None
        assert all("NHB" not in row.column_locator and "NHB" not in row.table_section_locator
            for row in session.scalars(select(models.InfrastructureColdStorageStatistic)))
        assert all("Rajasthan project row" not in row.row_locator
            for row in session.scalars(select(models.InfrastructureProject)))
    engine.dispose()


def test_demo_generator_refuses_other_database_paths(tmp_path):
    import pytest

    genuine_path = tmp_path / "agriintel.sqlite3"
    with pytest.raises(ValueError):
        generate_demo_database(genuine_path)
    assert not genuine_path.exists()
