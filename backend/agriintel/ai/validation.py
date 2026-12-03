"""Business-rule grounding beyond JSON schema conformance."""
from .schemas import Analysis, EvidenceContext


class InvalidAnalysis(ValueError):
    pass


def validate_grounding(analysis: Analysis, context: EvidenceContext) -> Analysis:
    allowed = {fact.id for fact in context.facts}
    for item in [*analysis.observations, *analysis.inconsistencies, *analysis.unresolved_questions,
                 *analysis.suggestions]:
        if not item.evidence_ids or not set(item.evidence_ids) <= allowed:
            raise InvalidAnalysis("AI result refers to missing or unsupported evidence")
    if analysis.abstained and analysis.suggestions:
        raise InvalidAnalysis("Abstained analysis cannot suggest corrections")
    return analysis
