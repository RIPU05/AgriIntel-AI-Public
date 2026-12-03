"""Readiness, bounded execution and in-process duplicate-request control."""
import os
from pathlib import Path
from threading import Lock
from time import monotonic

from .evidence import build_context
from .provider import OpenAIProvider, ProviderFailure, TestProvider
from .schemas import AnalysisRequest, AnalysisResponse
from .validation import validate_grounding


class AIService:
    def __init__(self, database_path: str | None, *, provider=None, enabled=None):
        self.enabled = enabled if enabled is not None else os.getenv("AGRIINTEL_AI_ENABLED", "false").lower() == "true"
        self.provider_name = os.getenv("AGRIINTEL_AI_PROVIDER", "none").lower()
        self.model = os.getenv("AGRIINTEL_AI_MODEL", "gpt-6-luna")
        self.synthetic = (os.getenv("AGRIINTEL_AI_SYNTHETIC_DB") == "1" and
            Path(database_path or "").name.startswith("agriintel-ai-synthetic-"))
        self.external_approved = os.getenv("AGRIINTEL_AI_EXTERNAL_PROCESSING_APPROVED") == "true"
        self.paid_calls_approved = os.getenv("AGRIINTEL_AI_PAID_CALLS_APPROVED") == "true"
        self.key_available = bool(os.getenv("OPENAI_API_KEY"))
        self.provider = provider
        self._lock = Lock()
        self._last: dict[int, float] = {}

    def readiness(self, client_host: str, *, allow_test_client=False):
        prerequisites = []
        if not self.enabled:
            prerequisites.append("AI is not enabled")
        if self.provider_name not in {"test", "openai"}:
            prerequisites.append("AI provider is not configured")
        if not self.model:
            prerequisites.append("AI model is not configured")
        if not self.synthetic:
            prerequisites.append("Only an explicitly marked synthetic database is permitted")
        if client_host not in {"127.0.0.1", "::1"} and not (allow_test_client and client_host == "testclient"):
            prerequisites.append("Loopback client required")
        if self.provider_name == "openai":
            if not self.external_approved:
                prerequisites.append("External synthetic processing is not authorized")
            if not self.paid_calls_approved:
                prerequisites.append("Paid model calls are not authorized")
            if not self.key_available:
                prerequisites.append("Provider credential is not configured")
        ready = not prerequisites
        return {"enabled": ready, "state": ("test_provider_available" if self.provider_name == "test" else
            "openai_configured") if ready else "disabled",
            "provider": self.provider_name if self.provider_name in {"test", "openai"} else "none",
            "model": self.model or None, "data_context": "synthetic_fixture" if self.synthetic else "local_research",
            "prerequisites": prerequisites, "live_provider_verified": False}

    def analyze(self, session, request: AnalysisRequest) -> AnalysisResponse:
        context = build_context(session, request.record_id)
        with self._lock:
            now = monotonic()
            if now - self._last.get(request.record_id, 0) < 30:
                raise ProviderFailure("Wait before requesting another analysis of this record")
            self._last[request.record_id] = now
        try:
            provider = self.provider or (TestProvider() if self.provider_name == "test" else
                OpenAIProvider(os.environ["OPENAI_API_KEY"]))
            result = provider.analyze(context, request.question, self.model)
            analysis = validate_grounding(result.analysis, context)
        except Exception:
            with self._lock:
                self._last.pop(request.record_id, None)
            raise
        return AnalysisResponse(provider=self.provider_name, model=self.model,
            test_output=self.provider_name == "test", record_id=context.record_id,
            source_id=context.source_id, facts=context.facts, analysis=analysis,
            usage_input_tokens=result.input_tokens, usage_output_tokens=result.output_tokens)
