"""Import and query operations; no HTTP or server-path handling here."""

import hashlib
import json
from datetime import date

from sqlalchemy import func, or_, select

from . import imports, models
from .review import values


def persist_import(session, *, source_id: str, pdf_path, input_path, retrieved_on: date):
    """Commit all rows or none. Exact claims are unique; differing claims survive."""
    if source_id not in imports.SOURCES:
        raise ValueError("Unknown registered source")
    imports.check_source_file(pdf_path, source_id=source_id)
    records = imports.import_fpos(input_path, source_id=source_id, retrieved_on=retrieved_on.isoformat())
    if not records:
        raise ValueError("Input contains no records")
    registry = imports.SOURCES[source_id]
    input_hash = records[0].input_sha256
    with session.begin():
        existing = session.scalar(select(models.ImportRun).where(models.ImportRun.source_id == source_id, models.ImportRun.input_sha256 == input_hash))
        if existing:
            return existing, True
        source = session.get(models.Source, source_id)
        if source is None:
            source = models.Source(id=registry.id, title=registry.title, publisher=registry.publisher,
                original_url=registry.url, publication_date=date.fromisoformat(registry.publication_date) if registry.publication_date else None,
                retrieval_date=retrieved_on, source_sha256=registry.source_sha256,
                reference_period_notes=registry.reference_period_note)
            session.add(source)
        elif source.source_sha256 != registry.source_sha256:
            raise ValueError("Stored source hash conflicts with registry")
        inserted = 0
        for record in records:
            raw = record.raw_values
            # A source locator plus complete raw row identifies an exact claim.
            claim_hash = hashlib.sha256(json.dumps([raw.get("page_number"), raw.get("row_number"), raw], sort_keys=True, ensure_ascii=False).encode()).hexdigest()
            if session.scalar(select(models.FpoRecord.id).where(models.FpoRecord.source_id == source_id, models.FpoRecord.claim_sha256 == claim_hash)) is not None:
                continue
            candidates = session.scalars(select(models.FpoRecord).where(models.FpoRecord.source_id == source_id,
                or_((models.FpoRecord.evidence_page == raw["page_number"]) &
                    (models.FpoRecord.evidence_row == raw["row_number"]),
                    (func.lower(models.FpoRecord.district) == (record.district or "").lower()) &
                    (func.lower(models.FpoRecord.normalized_fpo_name) == (record.fpo_name or "").lower())))).all()
            notes = list(record.review_notes)
            if candidates:
                notes.append("Possible duplicate or conflicting claim; compare independent evidence")
                for candidate in candidates:
                    candidate.duplicate_flag = True
                    candidate.review_notes = [*candidate.review_notes,
                        "Possible duplicate or conflicting claim; compare independent evidence"]
                    if candidate.review_status == "human_verified":
                        session.add(models.VerificationEvent(record_id=candidate.id,
                            reviewer="system:import", review_decision="request_review",
                            reason="New possible duplicate or conflicting claim imported",
                            previous_status="human_verified", new_status="needs_review",
                            previous_values=values(candidate), corrected_values=None,
                            evidence_checked=False))
                    if candidate.review_status != "rejected":
                        candidate.review_status = "needs_review"
            session.add(models.FpoRecord(source_id=source_id, state=raw.get("state"), district=record.district,
                raw_fpo_name=raw.get("fpo_name"), normalized_fpo_name=record.fpo_name,
                raw_registration_date=raw.get("registration_date"),
                normalized_registration_date=date.fromisoformat(record.registration_date) if record.registration_date else None,
                evidence_page=raw["page_number"], evidence_row=raw["row_number"],
                source_excerpt=raw.get("source_excerpt"), raw_values=raw,
                review_status="needs_review" if candidates else record.status,
                duplicate_flag=record.duplicate or bool(candidates),
                review_notes=notes, claim_sha256=claim_hash))
            inserted += 1
        run = models.ImportRun(source_id=source_id, input_sha256=input_hash,
            record_count=len(records), inserted_count=inserted, skipped_count=len(records)-inserted)
        session.add(run)
        session.flush()
    return run, False


def record_query(*, district=None, review_status=None, search=None):
    query = select(models.FpoRecord)
    if district:
        query = query.where(models.FpoRecord.district == district)
    if review_status:
        query = query.where(models.FpoRecord.review_status == review_status)
    if search:
        literal = search.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        query = query.where(models.FpoRecord.normalized_fpo_name.ilike(f"%{literal}%", escape="\\"))
    return query.order_by(models.FpoRecord.id)


def statistics(session):
    counts = dict(session.execute(select(models.FpoRecord.review_status, func.count()).group_by(models.FpoRecord.review_status)).all())
    return {"total_records": sum(counts.values()), "review_status_counts": counts,
        "total_sources": session.scalar(select(func.count()).select_from(models.Source)),
        "total_imports": session.scalar(select(func.count()).select_from(models.ImportRun))}


def crop_query(*, district=None, crop=None, category=None, reference_period=None, season=None,
               statistical_measure=None, unit=None, source_id=None, geography="district",
               review_status=None, category_level="all"):
    query = select(models.CropStatistic).join(models.Source)
    if geography != "all":
        query = query.where(models.CropStatistic.row_type == geography)
    if category_level == "individual":
        query = query.where(models.CropStatistic.normalized_crop_name != "total")
    elif category_level == "combined":
        query = query.where(models.CropStatistic.normalized_crop_name == "total")
    if district:
        query = query.where(models.CropStatistic.normalized_district_name == district)
    if crop:
        query = query.where(models.CropStatistic.normalized_crop_name == crop)
    if category:
        query = query.where(models.CropStatistic.normalized_crop_name == category)
    if reference_period:
        query = query.where(models.CropStatistic.reference_period == reference_period)
    if season:
        query = query.where(models.CropStatistic.season == season)
    if statistical_measure:
        query = query.where(models.CropStatistic.statistical_measure == statistical_measure)
    if unit:
        query = query.where(models.CropStatistic.normalized_unit == unit)
    if source_id:
        query = query.where(models.CropStatistic.source_id == source_id)
    if review_status:
        query = query.where(models.CropStatistic.review_status == review_status)
    return query.order_by(models.CropStatistic.id)


def market_arrival_query(*, district=None, commodity=None, category=None, reference_period=None,
                         unit=None, statistical_measure=None, source_id=None,
                         geography="district", review_status=None, category_level="all"):
    query = select(models.MarketArrival).join(models.Source)
    if geography != "all":
        query = query.where(models.MarketArrival.geographic_aggregation_level == geography)
    if category_level == "individual":
        query = query.where(models.MarketArrival.commodity_aggregation_level == "individual")
    elif category_level == "combined":
        query = query.where(models.MarketArrival.commodity_aggregation_level == "published_total")
    if district:
        query = query.where(models.MarketArrival.normalized_district_label == district)
    if commodity:
        query = query.where(models.MarketArrival.normalized_commodity_label == commodity)
    if category:
        query = query.where(models.MarketArrival.normalized_commodity_label == category)
    if reference_period:
        query = query.where(models.MarketArrival.reference_period == reference_period)
    if unit:
        query = query.where(models.MarketArrival.normalized_unit == unit)
    if statistical_measure:
        query = query.where(models.MarketArrival.statistical_measure == statistical_measure)
    if source_id:
        query = query.where(models.MarketArrival.source_id == source_id)
    if review_status:
        query = query.where(models.MarketArrival.review_status == review_status)
    return query.order_by(models.MarketArrival.id)
