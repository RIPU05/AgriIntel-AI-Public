"""Construct a minimal synthetic-only evidence context from persisted rows."""
from sqlalchemy.orm import Session

from .. import models
from .schemas import EvidenceContext, Fact


class EvidenceUnavailable(ValueError):
    pass


def build_context(session: Session, record_id: int) -> EvidenceContext:
    record = session.get(models.FpoRecord, record_id)
    if record is None:
        raise EvidenceUnavailable("Record not found")
    source = session.get(models.Source, record.source_id)
    if source is None or not source.id.startswith("synthetic_ai_"):
        raise EvidenceUnavailable("This source is not approved for AI processing")
    if not record.evidence_page or not record.evidence_row:
        raise EvidenceUnavailable("Evidence locator is missing")
    prefix = f"record:{record.id}"
    facts = [
        Fact(id=f"{prefix}:source", label="Source identity", value=f"{source.title} — {source.publisher}"[:220]),
        Fact(id=f"{prefix}:locator", label="Source page and row", value=f"Page {record.evidence_page}, row {record.evidence_row}"),
        Fact(id=f"{prefix}:raw_name", label="Original name", value=(record.raw_fpo_name or "Not reported")[:200]),
        Fact(id=f"{prefix}:normalized_name", label="Stored normalized name", value=(record.normalized_fpo_name or "Unresolved or not reported")[:200]),
        Fact(id=f"{prefix}:district", label="Stored district", value=(record.district or "Not reported")[:100]),
        Fact(id=f"{prefix}:raw_date", label="Original registration date", value=(record.raw_registration_date or "Not reported")[:80]),
        Fact(id=f"{prefix}:normalized_date", label="Stored normalized date", value=record.normalized_registration_date.isoformat() if record.normalized_registration_date else "Unresolved or not reported"),
        Fact(id=f"{prefix}:status", label="Review status", value=record.review_status),
        Fact(id=f"{prefix}:duplicate", label="Possible duplicate flag", value="Yes" if record.duplicate_flag else "No"),
        Fact(id=f"{prefix}:reference_period", label="Source reference period", value=source.reference_period_notes[:200]),
    ]
    if record.source_excerpt:
        facts.append(Fact(id=f"{prefix}:excerpt", label="Stored synthetic excerpt", value=record.source_excerpt[:900]))
    if sum(len(f.value) for f in facts) > 2200:
        raise EvidenceUnavailable("Evidence context exceeds the permitted size")
    return EvidenceContext(record_id=record.id, source_id=source.id, facts=facts)
