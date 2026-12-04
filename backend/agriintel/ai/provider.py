"""OpenAI Responses adapter and explicitly labelled deterministic test provider."""
from dataclasses import dataclass

from . import prompts
from .schemas import Analysis, EvidenceContext, Finding, Suggestion


class ProviderFailure(RuntimeError):
    def __init__(self, message: str, *, category: str = "provider_error"):
        super().__init__(message)
        self.category = category


@dataclass
class ProviderResult:
    analysis: Analysis
    input_tokens: int | None = None
    output_tokens: int | None = None
    reasoning_tokens: int | None = None


class TestProvider:
    """Synthetic fixture output, not model reasoning or a genuine finding."""
    def analyze(self, context: EvidenceContext, question: str, model: str) -> ProviderResult:
        by_label = {fact.label: fact for fact in context.facts}
        locator = by_label["Source page and row"]
        raw_date = by_label["Original registration date"]
        normalized = by_label["Stored normalized date"]
        duplicate = by_label["Possible duplicate flag"]
        unresolved = normalized.value == "Unresolved or not reported"
        question_unsupported = "price" in question.lower() or "current" in question.lower()
        observations = [Finding(kind="source_observation", text="A source row locator is stored.",
            evidence_ids=[locator.id])]
        questions = [Finding(kind="unresolved", text="The source row does not establish the requested current or price information.",
            evidence_ids=[locator.id])] if question_unsupported else (
            [Finding(kind="unresolved", text="The printed date has no stored normalized date.",
                evidence_ids=[raw_date.id, normalized.id])] if unresolved else [])
        inconsistencies = [Finding(kind="interpretation", text="The stored duplicate flag requires comparison with independent claims.",
            evidence_ids=[duplicate.id])] if duplicate.value == "Yes" else []
        if raw_date.value == "12.Okt.19" and not unresolved and normalized.value != "2019-10-12":
            inconsistencies.append(Finding(kind="interpretation",
                text="The stored normalized date may conflict with the printed synthetic date.",
                evidence_ids=[raw_date.id, normalized.id]))
        suggestions = [Suggestion(field="normalized_registration_date", proposed_value="2019-10-12",
            reason="The synthetic printed month 'Okt' may mean October; a human must confirm this interpretation.",
            evidence_ids=[raw_date.id, normalized.id])] if raw_date.value == "12.Okt.19" and unresolved and not question_unsupported else []
        return ProviderResult(Analysis(
            summary="TEST PROVIDER OUTPUT — inspect the cited synthetic facts; no model was called.",
            observations=observations, inconsistencies=inconsistencies, unresolved_questions=questions,
            suggestions=suggestions, limitations=["Synthetic deterministic fixture; no live model inference or human verification."],
            human_review_steps=["Check the original source and decide through the separate review workflow."],
            abstained=question_unsupported))


class OpenAIProvider:
    def __init__(self, api_key: str):
        from openai import OpenAI
        self.client = OpenAI(api_key=api_key, timeout=15.0, max_retries=0)

    def analyze(self, context: EvidenceContext, question: str, model: str) -> ProviderResult:
        try:
            response = self.client.responses.parse(model=model,
                input=[{"role": "system", "content": prompts.SYSTEM},
                    {"role": "user", "content": prompts.user_input(context, question)}],
                text_format=Analysis, store=False, max_output_tokens=900)
        except Exception as exc:
            category = {
                "AuthenticationError": "authentication_error",
                "RateLimitError": "rate_limit_or_quota",
                "APITimeoutError": "timeout",
                "BadRequestError": "invalid_request",
            }.get(type(exc).__name__, "provider_error")
            raise ProviderFailure("Model provider unavailable or request failed", category=category) from exc
        if response.status != "completed" or response.output_parsed is None:
            raise ProviderFailure("Model did not return a completed structured analysis")
        usage = response.usage
        output_details = getattr(usage, "output_tokens_details", None)
        return ProviderResult(response.output_parsed,
            getattr(usage, "input_tokens", None), getattr(usage, "output_tokens", None),
            getattr(output_details, "reasoning_tokens", None))
