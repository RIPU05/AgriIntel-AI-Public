"""Human review state machine and evidence-preserving decisions."""

from sqlalchemy import select

from . import models

TRANSITIONS = {
    "request_review": {"extracted": "needs_review", "human_verified": "needs_review"},
    "correct": {"extracted": "needs_review", "needs_review": "needs_review",
                "human_verified": "needs_review", "rejected": "needs_review"},
    "approve": {"extracted": "human_verified", "needs_review": "human_verified"},
    "reject": {"extracted": "rejected", "needs_review": "rejected", "human_verified": "rejected"},
    "resolve_duplicate": {"needs_review": "needs_review"},
}


class ReviewError(Exception):
    def __init__(self, status_code: int, message: str):
        self.status_code = status_code
        super().__init__(message)


def values(record):
    return {"normalized_fpo_name": record.normalized_fpo_name,
            "normalized_registration_date": record.normalized_registration_date.isoformat() if record.normalized_registration_date else None,
            "district": record.district}


def evidence(session, record_id):
    record = session.get(models.FpoRecord, record_id)
    if record is None:
        raise ReviewError(404, "Record not found")
    source = session.get(models.Source, record.source_id)
    return record, source


def history(session, record_id, *, legacy=False):
    evidence(session, record_id)
    if legacy:
        event = models.VerificationEvent
        columns = (event.id, event.record_id, event.reviewer, event.review_decision,
                   event.reason, event.previous_status, event.new_status, event.timestamp)
        rows = session.execute(select(*columns).where(event.record_id == record_id).order_by(event.id)).mappings().all()
        return [{**row, "previous_values": None, "corrected_values": None,
                 "evidence_checked": None} for row in rows]
    return session.scalars(select(models.VerificationEvent).where(
        models.VerificationEvent.record_id == record_id).order_by(models.VerificationEvent.id)).all()


def queue_query(*, district=None, review_status=None):
    query = select(models.FpoRecord).where(models.FpoRecord.review_status.in_(("extracted", "needs_review")))
    if district:
        query = query.where(models.FpoRecord.district == district)
    if review_status:
        query = query.where(models.FpoRecord.review_status == review_status)
    return query.order_by(models.FpoRecord.id)


def perform_review(session, *, record_id, action, reviewer, reason, evidence_checked, corrections=None):
    if not reviewer or not reviewer.strip() or not reason or not reason.strip():
        raise ReviewError(422, "Reviewer and reason are required")
    if action not in TRANSITIONS:
        raise ReviewError(422, "Unknown review action")
    with session.begin():
        record, source = evidence(session, record_id)
        previous_status = record.review_status
        if previous_status not in TRANSITIONS[action]:
            raise ReviewError(409, f"Cannot {action} from {previous_status}")
        if action != "correct" and corrections is not None:
            raise ReviewError(422, "Corrections are only valid with correct action")
        if action == "correct" and not corrections:
            raise ReviewError(422, "At least one corrected value is required")
        if corrections and not set(corrections) <= {"normalized_fpo_name", "normalized_registration_date", "district"}:
            raise ReviewError(422, "Only normalized name, date and district may be corrected")
        if action in {"approve", "resolve_duplicate"} and not evidence_checked:
            raise ReviewError(422, "Evidence-checked confirmation is required")
        previous_values = values(record)
        if action == "correct":
            for field, value in corrections.items():
                setattr(record, field, value)
        if action == "approve":
            if record.duplicate_flag:
                raise ReviewError(409, "Unresolved duplicate candidate")
            if not all((source.title, source.publisher, source.original_url, source.source_sha256,
                        record.evidence_page, record.evidence_row, record.source_excerpt,
                        record.raw_fpo_name, record.normalized_fpo_name, record.district)):
                raise ReviewError(409, "Required source or record evidence is missing")
            if record.raw_registration_date and not record.normalized_registration_date:
                raise ReviewError(409, "Registration date remains unresolved")
        if action == "resolve_duplicate":
            if not record.duplicate_flag:
                raise ReviewError(409, "Record is not a duplicate candidate")
            record.duplicate_flag = False
            record.review_notes = [*record.review_notes, f"Duplicate candidate resolved by {reviewer.strip()}: {reason.strip()}"]
        next_status = TRANSITIONS[action][previous_status]
        event = models.VerificationEvent(record_id=record.id, reviewer=reviewer.strip(),
            review_decision=action, reason=reason.strip(), previous_status=previous_status,
            new_status=next_status, previous_values=previous_values,
            corrected_values=values(record) if action == "correct" else None,
            evidence_checked=evidence_checked)
        session.add(event)
        session.flush()  # Approval trigger requires the event before status promotion.
        record.review_status = next_status
        session.flush()
    return record, event
