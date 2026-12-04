"""Bounded, deterministic research operations for Ask AgriIntel.

This module intentionally does not call a model. It uses predefined SQLAlchemy
queries and returns an explicitly labelled offline response mode. Evidence
references expose locators, not stored source excerpts.
"""
from __future__ import annotations

from collections import Counter
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .. import models, repository

ResearchIntent = Literal[
    "record_discovery", "name_search", "district_comparison", "review_distribution",
    "unresolved_values", "source_provenance", "potential_duplicates", "dataset_limitations",
    "evidence_inspection", "research_gaps", "unsupported",
]


class ResearchQuery(BaseModel):
    model_config = ConfigDict(extra="forbid")
    question: str = Field(min_length=1, max_length=300)
    district: str | None = Field(default=None, max_length=200)
    search: str | None = Field(default=None, max_length=200)
    review_status: Literal["extracted", "needs_review", "human_verified", "rejected"] | None = None
    limit: int = Field(default=25, ge=1, le=50)

    @field_validator("question")
    @classmethod
    def meaningful_question(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Research question cannot be blank")
        return value

    @field_validator("district", "search")
    @classmethod
    def trim_scope(cls, value: str | None) -> str | None:
        return value.strip() if value and value.strip() else None


class ResearchReference(BaseModel):
    record_id: int
    source_id: str
    label: str
    locator: str


class ResearchFinding(BaseModel):
    kind: Literal["observation", "limitation", "unresolved", "recommendation"]
    text: str = Field(min_length=1, max_length=600)
    references: list[ResearchReference] = Field(default_factory=list, max_length=12)


class ResearchMetric(BaseModel):
    label: str
    value: int
    note: str | None = None


class ResearchResponse(BaseModel):
    question: str
    intent: ResearchIntent
    response_mode: Literal["deterministic_offline", "test_provider", "live_model"]
    abstained: bool
    answer_summary: str = Field(min_length=1, max_length=900)
    findings: list[ResearchFinding] = Field(max_length=12)
    metrics: list[ResearchMetric] = Field(max_length=12)
    evidence_references: list[ResearchReference] = Field(max_length=12)
    unresolved_questions: list[str] = Field(max_length=8)
    limitations: list[str] = Field(max_length=8)
    suggested_followups: list[str] = Field(max_length=8)


class ResearchReadiness(BaseModel):
    enabled: bool
    response_mode: Literal["deterministic_offline"]
    model_dependent_available: bool
    dataset_scope: str
    capabilities: list[str]
    limitations: list[str]


class ResearchQueryError(ValueError):
    pass


BASE_LIMITATIONS = [
    "Rows are research claims, not confirmed unique organizations.",
    "Historical listings do not establish current operation.",
    "Extracted does not mean human verified.",
    "This dataset does not contain crop production, market prices or infrastructure measures.",
]

FOLLOWUPS = [
    "Which records require further review?",
    "Which registration dates remain unresolved?",
    "What sources and reference periods are available?",
    "What are the limitations of this dataset?",
]


def readiness() -> ResearchReadiness:
    return ResearchReadiness(
        enabled=True,
        response_mode="deterministic_offline",
        model_dependent_available=False,
        dataset_scope="Selected historical FPO source rows in the local SQLite database",
        capabilities=[
            "Search records by normalized FPO name",
            "Filter and compare district-level research rows",
            "Summarize review status and unresolved values",
            "Inspect source provenance and evidence locators",
            "Identify potential duplicate or conflicting rows",
        ],
        limitations=[*BASE_LIMITATIONS, "Live OpenAI evaluation is deferred; no external model call is made."],
    )


def _intent(question: str, query: ResearchQuery) -> ResearchIntent:
    text = question.lower()
    if any(term in text for term in ("market price", "crop production", "yield", "infrastructure", "currently operating")):
        return "unsupported"
    if any(term in text for term in ("limitation", "coverage", "what information needs", "gap")):
        return "research_gaps" if "gap" in text or "needs" in text else "dataset_limitations"
    if any(term in text for term in ("source", "publisher", "reference period", "provenance")):
        return "source_provenance"
    if any(term in text for term in ("duplicate", "conflict")):
        return "potential_duplicates"
    if any(term in text for term in ("unresolved", "missing", "registration date")):
        return "unresolved_values"
    if any(term in text for term in ("review status", "review distribution", "need review", "verified")):
        return "review_distribution"
    if any(term in text for term in ("compare", "comparison", "districts")):
        return "district_comparison"
    if any(term in text for term in ("evidence", "page", "row", "locator", "record ")):
        return "evidence_inspection"
    if query.search or any(term in text for term in ("find", "search", "records in", "records for")):
        return "name_search" if query.search else "record_discovery"
    return "record_discovery"


def _references(records: list[models.FpoRecord]) -> list[ResearchReference]:
    return [ResearchReference(record_id=record.id, source_id=record.source_id,
        label=record.normalized_fpo_name or record.raw_fpo_name or f"Record {record.id}",
        locator=f"Page {record.evidence_page}, row {record.evidence_row}") for record in records[:12]]


def _matching_total(session: Session, *, district: str | None, review_status: str | None,
                    search: str | None) -> int:
    query = repository.record_query(district=district, review_status=review_status, search=search)
    return session.scalar(select(func.count()).select_from(query.order_by(None).subquery())) or 0


def answer(session: Session, query: ResearchQuery) -> ResearchResponse:
    intent = _intent(query.question, query)
    if intent == "unsupported":
        return ResearchResponse(question=query.question, intent=intent, response_mode="deterministic_offline",
            abstained=True, answer_summary="This historical FPO dataset cannot answer that question without inventing unsupported agricultural facts.",
            findings=[ResearchFinding(kind="limitation", text="No crop, market-price, infrastructure or current-operation fields are available in the permitted dataset.")],
            metrics=[], evidence_references=[], unresolved_questions=["A permitted source covering the requested subject would be needed."],
            limitations=BASE_LIMITATIONS, suggested_followups=FOLLOWUPS)
    if intent in {"dataset_limitations", "research_gaps"}:
        text = "The available research is limited to selected historical FPO source rows and their provenance fields."
        return ResearchResponse(question=query.question, intent=intent, response_mode="deterministic_offline",
            abstained=False, answer_summary=text,
            findings=[ResearchFinding(kind="limitation", text=limitation) for limitation in BASE_LIMITATIONS],
            metrics=[], evidence_references=[], unresolved_questions=["Current operation and broader agricultural domains remain unmeasured."],
            limitations=BASE_LIMITATIONS, suggested_followups=FOLLOWUPS)

    records_query = repository.record_query(district=query.district, review_status=query.review_status, search=query.search)
    records = session.scalars(records_query.limit(query.limit)).all()
    total = _matching_total(session, district=query.district, review_status=query.review_status, search=query.search)
    references = _references(records)
    metrics: list[ResearchMetric] = [ResearchMetric(label="Matching research rows", value=total,
        note="Rows, not confirmed unique organizations")]
    findings: list[ResearchFinding] = []
    unresolved_questions: list[str] = []
    abstained = False

    if intent == "district_comparison":
        counts = Counter(record.district or "Not reported" for record in records)
        metrics.extend(ResearchMetric(label=district, value=count, note="Research rows")
                       for district, count in sorted(counts.items()))
        findings.append(ResearchFinding(kind="observation",
            text="District counts were calculated from the retrieved local research rows; they do not establish district coverage or unique organizations.",
            references=references))
    elif intent == "review_distribution":
        counts = Counter(record.review_status for record in records)
        metrics.extend(ResearchMetric(label=status.replace("_", " "), value=counts.get(status, 0),
            note="Stored review state") for status in ("extracted", "needs_review", "human_verified", "rejected"))
        findings.append(ResearchFinding(kind="observation",
            text="Review-state counts reflect stored workflow states. Extracted rows have not been human verified.", references=references))
    elif intent == "unresolved_values":
        unresolved = [record for record in records if record.raw_registration_date and not record.normalized_registration_date]
        metrics = [ResearchMetric(label="Rows with unresolved registration dates", value=len(unresolved), note="Raw date present; normalized date missing")]
        unresolved_refs = _references(unresolved)
        findings.append(ResearchFinding(kind="unresolved",
            text="The listed rows retain printed registration-date text without a stored normalized date. Any interpretation requires human source review.",
            references=unresolved_refs))
        unresolved_questions.append("Which printed date formats can be confirmed against the original source?")
    elif intent == "potential_duplicates":
        duplicates = [record for record in records if record.duplicate_flag]
        metrics = [ResearchMetric(label="Potential duplicate or conflict rows", value=len(duplicates), note="Candidate flag; no automatic merge")]
        findings.append(ResearchFinding(kind="unresolved",
            text="Flagged rows are candidates for comparison, not proof that two rows describe the same organization.", references=_references(duplicates)))
        unresolved_questions.append("Which independent source claims should be compared before any decision?")
    elif intent == "source_provenance":
        source_ids = {record.source_id for record in records}
        sources = session.scalars(select(models.Source).where(models.Source.id.in_(source_ids))).all() if source_ids else []
        metrics = [ResearchMetric(label="Sources represented", value=len(sources), note="Source register entries")]
        for source in sources[:8]:
            findings.append(ResearchFinding(kind="observation",
                text=f"{source.title} was published by {source.publisher}; retrieved {source.retrieval_date.isoformat()}. Reference period: {source.reference_period_notes}",
                references=[reference for reference in references if reference.source_id == source.id][:12]))
    elif intent == "evidence_inspection":
        findings.append(ResearchFinding(kind="observation",
            text="The response identifies permitted evidence locators. Open a referenced record to inspect its raw and normalized values, source metadata and review history.", references=references))
    else:
        scope = f" in {query.district}" if query.district else ""
        findings.append(ResearchFinding(kind="observation",
            text=f"The local database returned {total} historical research row(s){scope}.", references=references))

    if not records and intent not in {"source_provenance", "unresolved_values", "potential_duplicates"}:
        findings.append(ResearchFinding(kind="unresolved", text="No rows match this bounded scope; this does not establish that research is complete."))
        unresolved_questions.append("Would a different district, normalized-name search or permitted source answer the question?")
    if total > query.limit:
        findings.append(ResearchFinding(kind="limitation", text=f"Only the first {query.limit} matching rows were retrieved; narrow the scope for a complete bounded view."))
    answer_summary = (f"Deterministic offline research found {total} matching historical row(s)."
                      if intent not in {"source_provenance", "unresolved_values", "potential_duplicates"}
                      else "Deterministic offline research summarized the requested stored field without changing any record.")
    return ResearchResponse(question=query.question, intent=intent, response_mode="deterministic_offline",
        abstained=abstained, answer_summary=answer_summary, findings=findings, metrics=metrics,
        evidence_references=references, unresolved_questions=unresolved_questions,
        limitations=BASE_LIMITATIONS, suggested_followups=FOLLOWUPS)
