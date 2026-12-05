"""Bounded, deterministic research operations for Ask AgriIntel.

This module intentionally does not call a model. It uses predefined SQLAlchemy
queries and returns an explicitly labelled offline response mode. Evidence
references expose locators, not stored source excerpts.
"""
from __future__ import annotations

from collections import Counter
import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .. import models, repository
from ..database import crop_schema_installed, infrastructure_schema_installed, market_schema_installed

ResearchDomain = Literal["fpo", "crop", "market", "warehouse", "cold_storage", "project"]
DOMAIN_LABELS: dict[ResearchDomain, str] = {
    "fpo": "FPO", "crop": "Crop", "market": "Market", "warehouse": "Warehouse directory",
    "cold_storage": "Historical cold-storage", "project": "Infrastructure project",
}
DOMAIN_MODELS = {
    "fpo": models.FpoRecord, "crop": models.CropStatistic, "market": models.MarketArrival,
    "warehouse": models.InfrastructureWarehouse,
    "cold_storage": models.InfrastructureColdStorageStatistic, "project": models.InfrastructureProject,
}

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
    domain: ResearchDomain = "fpo"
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
    data_context: Literal["genuine", "synthetic", "mixed", "empty"]
    capabilities: list[str]
    limitations: list[str]


class ResearchQueryError(ValueError):
    pass


BASE_LIMITATIONS = [
    "Rows are research claims, not confirmed unique organizations.",
    "Historical listings do not establish current operation.",
    "Extracted does not mean human verified.",
    "FPO rows do not themselves contain crop production, market arrivals or infrastructure measurements.",
]

FOLLOWUPS = [
    "Which records require further review?",
    "Which registration dates remain unresolved?",
    "What sources and reference periods are available?",
    "What are the limitations of this dataset?",
]


def _availability(session: Session) -> dict[ResearchDomain, tuple[str, int]]:
    bind = session.get_bind()
    infrastructure_installed = infrastructure_schema_installed(bind)
    installed = {
        "fpo": True,
        "crop": crop_schema_installed(bind),
        "market": market_schema_installed(bind),
        "warehouse": infrastructure_installed,
        "cold_storage": infrastructure_installed,
        "project": infrastructure_installed,
    }
    availability: dict[ResearchDomain, tuple[str, int]] = {}
    for domain, model in DOMAIN_MODELS.items():
        if not installed[domain]:
            availability[domain] = ("schema not installed", 0)
            continue
        count = session.scalar(select(func.count()).select_from(model)) or 0
        availability[domain] = ("available" if count else "empty", count)
    return availability


def readiness(session: Session) -> ResearchReadiness:
    availability = _availability(session)
    source_ids = session.scalars(select(models.Source.id)).all()
    synthetic = sum(source_id.startswith("synthetic_") for source_id in source_ids)
    context = ("empty" if not source_ids else "synthetic" if synthetic == len(source_ids)
               else "mixed" if synthetic else "genuine")
    scope = "; ".join(f"{DOMAIN_LABELS[domain]}: {state} ({count} stored {'row' if count == 1 else 'rows'})"
                      for domain, (state, count) in availability.items())
    return ResearchReadiness(
        enabled=True,
        response_mode="deterministic_offline",
        model_dependent_available=False,
        dataset_scope=scope,
        data_context=context,
        capabilities=[
            "Search records by normalized FPO name",
            "Filter and compare district-level research rows",
            "Summarize review status and unresolved values",
            "Inspect source provenance and evidence locators",
            "Identify potential duplicate or conflicting rows",
            "Inspect separately stored crop, market, warehouse, cold-storage and project observations when available",
        ],
        limitations=[f"{DOMAIN_LABELS[domain]} dataset unavailable: {state}."
                     for domain, (state, _) in availability.items() if state != "available"]
                    + ["Historical observations across domains are not directly comparable; no cross-domain totals or ratios are calculated.",
                       "Live OpenAI evaluation is deferred; no external model call is made."],
    )


def _intent(question: str, query: ResearchQuery) -> ResearchIntent:
    text = question.lower()
    if any(term in text for term in ("market price", "yield", "currently operating")):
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


def _requested_domains(question: str) -> list[ResearchDomain]:
    text = question.lower()
    selected: set[ResearchDomain] = set()
    if any(term in text for term in ("fpo", "cooperative", "registration date", "organization")):
        selected.add("fpo")
    if any(term in text for term in ("crop", "production")):
        selected.add("crop")
    if any(term in text for term in ("market", "arrival", "mandi")):
        selected.add("market")
    if "warehouse" in text:
        selected.add("warehouse")
    if any(term in text for term in ("cold storage", "cold-storage", "storage capacity", "capacity utilization")):
        selected.add("cold_storage")
    if "project" in text:
        selected.add("project")
    if "infrastructure" in text and not selected.intersection({"warehouse", "cold_storage", "project"}):
        selected.update(("warehouse", "cold_storage", "project"))
    if not selected and any(term in text for term in ("available domains", "domains are available", "all domains", "agricultural sources", "sources are available")):
        selected.update(DOMAIN_LABELS)
    return [domain for domain in DOMAIN_LABELS if domain in selected]


def _domain_rows(session: Session, domain: ResearchDomain, query: ResearchQuery, limit: int):
    model = DOMAIN_MODELS[domain]
    statement = select(model).order_by(model.id)
    if query.district:
        column = {
            "fpo": models.FpoRecord.district,
            "crop": models.CropStatistic.normalized_district_name,
            "market": models.MarketArrival.normalized_district_label,
            "warehouse": models.InfrastructureWarehouse.normalized_district_label,
            "cold_storage": models.InfrastructureColdStorageStatistic.district,
            "project": models.InfrastructureProject.normalized_district_label,
        }[domain]
        statement = statement.where(column == query.district)
    if query.review_status:
        statement = statement.where(model.review_status == query.review_status)
    if domain == "fpo" and query.search:
        statement = repository.record_query(district=query.district, review_status=query.review_status,
                                            search=query.search)
    if domain == "crop":
        statement = statement.where(models.CropStatistic.statistical_measure == "production")
    count = session.scalar(select(func.count()).select_from(statement.order_by(None).subquery())) or 0
    return count, session.scalars(statement.limit(limit)).all()


def _raw(value: str | None, parsed: str | None = None) -> str:
    if value is None or value == "":
        return "not reported"
    if parsed is None and value in {"-", "—", "NA", "N/A"}:
        return f"unresolved ({value})"
    return value


def _domain_finding(session: Session, domain: ResearchDomain, row) -> tuple[ResearchFinding, ResearchReference]:
    if domain == "fpo":
        label = row.normalized_fpo_name or row.raw_fpo_name or f"FPO row {row.id}"
        locator = f"Page {row.evidence_page}, row {row.evidence_row}"
        detail = f"Historical FPO listing in {row.district or 'district not reported'}; registration date {_raw(row.raw_registration_date)}."
    elif domain == "crop":
        label = row.normalized_crop_name
        locator = f"Physical page {row.physical_pdf_page}, {row.row_locator}, {row.column_locator}"
        detail = (f"Crop production observation: {label}, {row.normalized_district_name}, {row.reference_period}, "
                  f"{_raw(row.original_numeric_value, str(row.parsed_numeric_value) if row.parsed_numeric_value is not None else None)} "
                  f"{row.original_unit or 'unit not reported'}; {row.row_type} scope.")
    elif domain == "market":
        label = row.normalized_commodity_label
        locator = f"Physical page {row.physical_pdf_page}, {row.row_locator}, {row.column_locator}"
        detail = (f"Historical market arrival: {label}, {row.original_district_label}, {row.reference_period}, "
                  f"{_raw(row.original_numeric_value, row.parsed_decimal_text)} {row.original_measurement_unit or 'unit not reported'}; "
                  f"{row.geographic_aggregation_level} scope, historical boundary {row.historical_geographic_scope}.")
    elif domain == "warehouse":
        label = row.original_warehouse_location or "Warehouse location not reported"
        locator = row.evidence_locator
        detail = (f"Warehouse directory entry: {label}, {row.original_district_label or 'district not reported'}; "
                  f"reference date {row.reference_date or 'not reported'}. This is not a verified operational facility.")
    elif domain == "cold_storage":
        label = row.statistical_measure
        locator = f"Physical page {row.physical_pdf_page}, {row.row_locator}, {row.column_locator}"
        detail = (f"Historical cold-storage statistic: {label}, {row.facility_category}, "
                  f"{row.district or row.state} ({row.geographic_aggregation_level}), {row.reference_period}, "
                  f"{_raw(row.original_numeric_value, row.parsed_decimal_text)} "
                  f"{row.original_measurement_unit or 'unit not reported'}.")
    else:
        label = row.original_project_name or "Project name not reported"
        locator = f"Physical page {row.physical_pdf_page}, {row.row_locator}"
        detail = (f"Infrastructure project: {label}, {row.original_district_label or 'district not reported'}, "
                  f"reference {row.reference_date}; reported status {_raw(row.original_reported_status)}; "
                  f"cost {_raw(row.original_project_cost, row.parsed_project_cost_text)}, "
                  f"grant {_raw(row.original_revised_grant, row.parsed_revised_grant_text)} "
                  f"{row.original_monetary_unit}. Completion does not establish current facility operation.")
    source = session.get(models.Source, row.source_id)
    source_text = f" Source: {source.title}." if source else ""
    status = "extracted, not human verified" if row.review_status == "extracted" else row.review_status.replace("_", " ")
    reference = ResearchReference(domain=domain, record_id=row.id, source_id=row.source_id,
                                  label=label, locator=locator)
    finding = ResearchFinding(kind="observation", text=(detail + source_text + f" Review status: {status}.")[:600],
                              references=[reference])
    return finding, reference


def _answer_domains(session: Session, query: ResearchQuery, domains: list[ResearchDomain],
                    intent: ResearchIntent) -> ResearchResponse:
    availability = _availability(session)
    findings: list[ResearchFinding] = []
    references: list[ResearchReference] = []
    metrics: list[ResearchMetric] = []
    unavailable: list[str] = []
    available: list[str] = []
    per_domain = min(query.limit, 12 if len(domains) == 1 else max(1, 12 // len(domains)))
    for domain in domains:
        label = DOMAIN_LABELS[domain]
        state, _ = availability[domain]
        if state != "available":
            unavailable.append(label)
            findings.append(ResearchFinding(kind="limitation", text=f"{label} dataset unavailable: {state}. No observations were searched."))
            continue
        count, rows = _domain_rows(session, domain, query, per_domain)
        available.append(label)
        metrics.append(ResearchMetric(label=f"{label} matching rows", value=count,
                                      note="Stored claims; not verified unique entities or a statistical total"))
        if count == 0:
            findings.append(ResearchFinding(kind="unresolved", text=f"No {label} rows match this exact scope; the dataset exists, but no result was substituted."))
        for row in rows:
            finding, reference = _domain_finding(session, domain, row)
            findings.append(finding)
            references.append(reference)
    if available:
        summary = (f"Read-only observations: {', '.join(available)}." if any(metric.value for metric in metrics)
                   else f"Available datasets have no rows matching this scope: {', '.join(available)}.")
        if unavailable:
            summary += f" Unavailable datasets were not searched: {', '.join(unavailable)}."
    else:
        summary = f"Requested dataset unavailable in this database: {', '.join(unavailable)}. No observations were searched."
    limitations = ["Historical records are source claims, not current operational facts or human verification.",
                   "Cross-domain observations remain separate and are not comparable totals or ratios."]
    limitations += [f"{label} dataset unavailable; no observations searched." for label in unavailable]
    if query.search and any(domain != "fpo" for domain in domains):
        limitations.append("The FPO name-search field applies only to FPO rows, not other research domains.")
    if any(metric.value > per_domain for metric in metrics):
        limitations.append(f"At most {per_domain} rows per available domain are displayed; narrow the scope to inspect more.")
    return ResearchResponse(question=query.question, intent=intent, response_mode="deterministic_offline",
        abstained=not available, answer_summary=summary, findings=findings[:12], metrics=metrics,
        evidence_references=references[:12], unresolved_questions=[], limitations=limitations[:8],
        suggested_followups=["Open a cited record to inspect source evidence and review status."])


def answer(session: Session, query: ResearchQuery) -> ResearchResponse:
    intent = _intent(query.question, query)
    domains = _requested_domains(query.question)
    text = query.question.lower()
    prohibited = ("shortage", "storage gap", "supply gap", "demand gap", "marketed surplus", "supply-demand", "investment recommendation", "recommend an investment", "capacity gap", "currently operating", "currently operate", "current operation", "market price")
    if (re.search(r"\b(?:ratio|ratios|yield|operational|prices)\b", text) or any(term in text for term in prohibited)
            or ("warehouse" in text and "capacity" in text)
            or (len(domains) > 1 and any(term in text for term in ("calculate", "combine", "sum ")))):
        return ResearchResponse(question=query.question, intent="unsupported", response_mode="deterministic_offline",
            abstained=True, answer_summary="The requested calculation or current-state conclusion is not supported by separate historical source claims.",
            findings=[ResearchFinding(kind="limitation", text="No cross-domain ratios, shortages, surplus, operational counts or investment recommendations are inferred.")],
            metrics=[], evidence_references=[], unresolved_questions=[],
            limitations=["Incompatible source periods, units, geography and measures must not be combined."],
            suggested_followups=["Inspect each domain and its source evidence separately."])
    if domains and (domains != ["fpo"] or "available" in text or "source" in text):
        return _answer_domains(session, query, domains, intent)
    if not domains and intent in {"dataset_limitations", "research_gaps"}:
        availability = _availability(session)
        findings = [ResearchFinding(kind="limitation", text=f"{DOMAIN_LABELS[domain]}: {state}; {count} stored rows.")
                    for domain, (state, count) in availability.items()]
        return ResearchResponse(question=query.question, intent=intent, response_mode="deterministic_offline",
            abstained=False, answer_summary="The local database has separate domain availability; unavailable datasets were not searched.",
            findings=findings, metrics=[], evidence_references=[], unresolved_questions=[],
            limitations=["Historical claims are not current operational facts or human verification.",
                         "Different domains, periods, units and geographic boundaries are not directly comparable."],
            suggested_followups=["Ask about an available domain and open its cited evidence."])
    if intent == "unsupported":
        return ResearchResponse(question=query.question, intent=intent, response_mode="deterministic_offline",
            abstained=True, answer_summary="This historical FPO dataset cannot answer that question without inventing unsupported agricultural facts.",
            findings=[ResearchFinding(kind="limitation", text="Current market prices, yields and operational status cannot be inferred from these historical records.")],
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
