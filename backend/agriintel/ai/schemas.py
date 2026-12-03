"""Bounded structured AI analysis representations."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class Fact(BaseModel):
    id: str
    label: str
    value: str


class EvidenceContext(BaseModel):
    record_id: int
    source_id: str
    facts: list[Fact] = Field(min_length=1, max_length=12)


class Finding(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: Literal["source_observation", "interpretation", "unresolved"]
    text: str = Field(min_length=1, max_length=500)
    evidence_ids: list[str] = Field(min_length=1, max_length=6)


class Suggestion(BaseModel):
    model_config = ConfigDict(extra="forbid")
    field: Literal["normalized_fpo_name", "normalized_registration_date", "district"]
    proposed_value: str = Field(min_length=1, max_length=200)
    reason: str = Field(min_length=1, max_length=500)
    evidence_ids: list[str] = Field(min_length=1, max_length=6)


class Analysis(BaseModel):
    model_config = ConfigDict(extra="forbid")
    summary: str = Field(min_length=1, max_length=600)
    observations: list[Finding] = Field(max_length=8)
    inconsistencies: list[Finding] = Field(max_length=6)
    unresolved_questions: list[Finding] = Field(max_length=6)
    suggestions: list[Suggestion] = Field(max_length=6)
    limitations: list[str] = Field(max_length=6)
    human_review_steps: list[str] = Field(max_length=6)
    abstained: bool


class AnalysisRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    record_id: int = Field(ge=1)
    question: str = Field(default="What does this source row support, and what remains unresolved?", min_length=1, max_length=200)

    @field_validator("question")
    @classmethod
    def meaningful_question(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Question cannot be blank")
        return value.strip()


class AnalysisResponse(BaseModel):
    provider: Literal["test", "openai"]
    model: str
    test_output: bool
    record_id: int
    source_id: str
    facts: list[Fact]
    analysis: Analysis
    usage_input_tokens: int | None = None
    usage_output_tokens: int | None = None


class Readiness(BaseModel):
    enabled: bool
    state: Literal["disabled", "test_provider_available", "openai_configured"]
    provider: Literal["none", "test", "openai"]
    model: str | None
    data_context: Literal["local_research", "synthetic_fixture"]
    prerequisites: list[str]
    live_provider_verified: bool = False
