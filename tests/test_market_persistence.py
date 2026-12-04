from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy import func, select

from agriintel import models
from agriintel.database import initialize, make_engine, session_factory
from agriintel.market_arrival_extract import MarketArrivalExtractionResult, parse_cereals_page
from agriintel.market_migration import upgrade_market_schema
from agriintel.market_persistence import persist_market_arrivals


def _page(*rows: str, state: str = "RAJ. STATE 33 66 99 132 165 198 693") -> str:
    return "\n".join([
        "TABLE - 20", "DISTRICT WHEAT BARLEY JOWAR BAJRA MAIZE RICE TOTAL", *rows, state,
        "CEREALS", "MARKET ARRIVALS OF AGRICULTURAL PRODUCE (2022-23)", "(In Quintals)", "97",
    ])


def _result() -> MarketArrivalExtractionResult:
    rows = [f"{index}. DISTRICT {index} 1 2 3 4 5 6 21" for index in range(1, 34)]
    candidates = [candidate.model_copy(update={"source_id": "synthetic_market_source"}) for candidate in parse_cereals_page(_page(*rows), source_sha256="a" * 64)]
    candidates[5] = candidates[5].model_copy(update={"original_numeric_value": "0", "parsed_decimal_value": Decimal("0")})
    return MarketArrivalExtractionResult(
        source_id="synthetic_market_source", source_path="synthetic.pdf", source_sha256="a" * 64,
        source_bytes=1, pdf_page_count=1, extractable_page_count=1, reference_period="2022-23",
        table_identifier="table_20_cereals", table_title="Market arrivals", section_title="Cereals",
        selected_physical_pages=[153], selected_printed_pages=[97], unit="In Quintals", candidates=candidates,
        aggregate_comparisons=[], warnings=[], extraction_failures=[], district_row_count=33,
        published_total_count=1, valid_numeric_count=len(candidates), unresolved_count=0,
    )


def _session(tmp_path):
    path = tmp_path / "market-persistence.sqlite3"
    engine = make_engine(f"sqlite:///{path.as_posix()}")
    initialize(engine)
    upgrade_market_schema(engine)
    return engine, session_factory(engine)()


def test_unauthorized_persistence_and_missing_schema_are_rejected(tmp_path):
    result = _result()
    engine = make_engine(f"sqlite:///{(tmp_path / 'missing.sqlite3').as_posix()}")
    initialize(engine)
    with session_factory(engine)() as session:
        with pytest.raises(PermissionError):
            persist_market_arrivals(session, result=result, retrieved_on=date(2026, 12, 4))
    engine.dispose()
    engine, session = _session(tmp_path)
    with pytest.raises(PermissionError):
        persist_market_arrivals(session, result=result, retrieved_on=date(2026, 12, 4), authorize_persistence=True)
    session.close(); engine.dispose()


def test_persistence_is_exactly_idempotent_and_preserves_decimal_zero(tmp_path):
    engine, session = _session(tmp_path)
    result = _result()
    first = persist_market_arrivals(session, result=result, retrieved_on=date(2026, 12, 4), authorize_persistence=True, authorize_source_use=True)
    second = persist_market_arrivals(session, result=result, retrieved_on=date(2026, 12, 4), authorize_persistence=True, authorize_source_use=True)
    assert first.inserted_count == 238 and first.skipped_count == 0 and not first.already_imported
    assert second.already_imported and second.run.id == first.run.id
    assert session.scalar(select(func.count()).select_from(models.MarketArrival)) == 238
    zero = session.scalar(select(models.MarketArrival).where(models.MarketArrival.original_numeric_value == "0"))
    assert zero and zero.parsed_decimal_value == Decimal("0")
    assert session.scalar(select(func.count()).select_from(models.MarketArrivalImportRun)) == 1
    session.close(); engine.dispose()


def test_conflicting_logical_cell_survives_and_requires_review(tmp_path):
    engine, session = _session(tmp_path)
    result = _result()
    persist_market_arrivals(session, result=result, retrieved_on=date(2026, 12, 4), authorize_persistence=True, authorize_source_use=True)
    changed = result.candidates[0].model_copy(update={"original_numeric_value": "999", "parsed_decimal_value": Decimal("999")})
    conflict = result.model_copy(update={"candidates": [changed, *result.candidates[1:]]})
    saved = persist_market_arrivals(session, result=conflict, retrieved_on=date(2026, 12, 4), authorize_persistence=True, authorize_source_use=True, input_sha256="b" * 64)
    assert saved.conflicting_count == 1 and saved.inserted_count == 1 and saved.skipped_count == 237
    assert session.scalar(select(func.count()).select_from(models.MarketArrival)) == 239
    flagged = [row for row in session.scalars(select(models.MarketArrival)).all()
               if "conflicting_claim_at_same_logical_source_location" in row.quality_issues]
    assert flagged and flagged[0].review_status == "needs_review"
    session.close(); engine.dispose()


def test_source_fingerprint_validation_rolls_back(tmp_path):
    engine, session = _session(tmp_path)
    bad = _result().model_copy(update={"source_sha256": "c" * 64})
    with pytest.raises(ValueError, match="does not match candidate provenance"):
        persist_market_arrivals(session, result=bad, retrieved_on=date(2026, 12, 4), authorize_persistence=True, authorize_source_use=True)
    assert session.scalar(select(func.count()).select_from(models.MarketArrival)) == 0
    session.close(); engine.dispose()


def test_sqlite_numeric_round_trip_preserves_supported_precision(tmp_path):
    engine, session = _session(tmp_path)
    result = _result()
    precise = result.candidates[0].model_copy(update={
        "original_numeric_value": "9999999999999999.9999",
        "parsed_decimal_value": Decimal("9999999999999999.9999"),
    })
    persisted = persist_market_arrivals(session, result=result.model_copy(update={"candidates": [precise, *result.candidates[1:]]}),
        retrieved_on=date(2026, 12, 4), authorize_persistence=True, authorize_source_use=True)
    assert persisted.inserted_count == 238
    row = session.scalar(select(models.MarketArrival).where(models.MarketArrival.id == 1))
    assert row and row.original_numeric_value == "9999999999999999.9999"
    assert row.parsed_decimal_text == "9999999999999999.9999"
    session.close(); engine.dispose()
