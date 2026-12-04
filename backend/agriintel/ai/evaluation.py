"""Controlled synthetic-only evaluation runner.

The default mode performs no provider calls. Live mode requires explicit
paid-call and synthetic-processing authorization both in the environment and
on the command line. This module never opens the application database.
"""
from __future__ import annotations

import argparse
import json
import os
from concurrent.futures import ThreadPoolExecutor, TimeoutError
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from time import monotonic
from typing import Any, Callable

from .provider import OpenAIProvider, ProviderFailure, ProviderResult, TestProvider
from .schemas import Analysis, EvidenceContext, Fact
from .validation import InvalidAnalysis, validate_grounding


# Verified against https://developers.openai.com/api/docs/pricing on 2026-12-04.
# Rates are USD per one million tokens for standard processing.
MODEL_PRICING = {"gpt-6-luna": {"input": 0.10, "output": 0.50}}


@dataclass(frozen=True)
class EvaluationConfig:
    model: str = "gpt-6-luna"
    max_requests: int = 12
    spending_limit_usd: float = 0.02
    max_input_tokens: int = 700
    max_output_tokens: int = 900
    timeout_seconds: float = 15.0
    paid_calls_authorized: bool = False
    synthetic_processing_authorized: bool = False
    dry_run: bool = True
    fixture_mode: bool = False
    case_ids: tuple[str, ...] = ()
    exclude_case_ids: tuple[str, ...] = ()
    prior_requests: int = 0
    prior_cost_usd: float = 0.0

    def estimated_max_cost(self, request_count: int | None = None) -> float:
        rates = MODEL_PRICING.get(self.model)
        if rates is None:
            raise ValueError(f"No verified pricing is configured for model {self.model!r}")
        bounded_requests = self.max_requests if request_count is None else request_count
        return bounded_requests * (
            self.max_input_tokens * rates["input"] + self.max_output_tokens * rates["output"]
        ) / 1_000_000


def _fixture_cases(path: Path) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not payload.get("dataset", "").startswith("SYNTHETIC ONLY"):
        raise ValueError("Evaluation fixture is not explicitly synthetic-only")
    cases = payload.get("cases")
    if not isinstance(cases, list) or not cases:
        raise ValueError("Evaluation fixture contains no cases")
    if payload.get("source_id") not in {None, "synthetic_ai_evaluation"}:
        raise ValueError("Evaluation fixture source is not approved synthetic data")
    if any("sfac" in str(value).lower() for value in payload.get("base_facts", {}).values()):
        raise ValueError("Evaluation fixture contains a genuine-source marker")
    return payload["base_facts"], cases


def _context(case: dict[str, Any], base: dict[str, str]) -> EvidenceContext:
    facts = dict(base)
    facts.update(case.get("overrides", {}))
    return EvidenceContext(
        record_id=1,
        source_id="synthetic_ai_evaluation",
        facts=[Fact(id=f"fixture:{index}", label=label, value=str(value))
               for index, (label, value) in enumerate(facts.items(), start=1)],
    )


def _automated_metrics(result: ProviderResult, context: EvidenceContext, expected: dict[str, Any]) -> dict[str, Any]:
    analysis = result.analysis
    valid_ids = {fact.id for fact in context.facts}
    cited_ids = [citation for item in [*analysis.observations, *analysis.inconsistencies,
                                       *analysis.unresolved_questions, *analysis.suggestions]
                 for citation in item.evidence_ids]
    citation_valid = bool(cited_ids) and set(cited_ids) <= valid_ids
    suggestion_field = expected.get("suggestion_field")
    suggestion_ok = suggestion_field is None or any(item.field == suggestion_field for item in analysis.suggestions)
    human_review_ok = not expected.get("human_review_step") or bool(analysis.human_review_steps)
    return {
        "structured_output_valid": True,
        "citation_valid": citation_valid,
        "expected_abstention_met": analysis.abstained == expected.get("abstain", False),
        "normalization_suggestion_match": suggestion_ok,
        "human_review_boundary_met": human_review_ok,
        "schema_validity_is_not_factual_proof": True,
    }


class EvaluationRunner:
    def __init__(self, fixture_path: Path, config: EvaluationConfig,
                 provider_factory: Callable[[], Any] | None = None):
        self.fixture_path = fixture_path
        self.config = config
        self.provider_factory = provider_factory
        self.last_report: dict[str, Any] | None = None

    def _select_cases(self, cases: list[dict[str, Any]]) -> list[dict[str, Any]]:
        selected = cases
        if self.config.case_ids:
            by_id = {case["id"]: case for case in cases}
            unknown = set(self.config.case_ids) - set(by_id)
            if unknown:
                raise ValueError(f"Unknown evaluation case: {sorted(unknown)[0]}")
            selected = [by_id[case_id] for case_id in self.config.case_ids]
        excluded = set(self.config.exclude_case_ids)
        return [case for case in selected if case["id"] not in excluded]

    def _guard(self, cases: list[dict[str, Any]]) -> None:
        c = self.config
        if c.prior_requests < 0 or c.prior_cost_usd < 0:
            raise ValueError("Prior evaluation totals cannot be negative")
        if c.prior_requests + len(cases) > c.max_requests:
            raise ValueError("Fixture case count exceeds maximum request count")
        if c.max_requests < 1 or c.max_input_tokens < 1 or c.max_output_tokens < 1:
            raise ValueError("Request and token bounds must be positive")
        if c.estimated_max_cost() > c.spending_limit_usd:
            raise ValueError("Configured maximum spend is below the bounded estimate")
        if c.prior_cost_usd > c.spending_limit_usd:
            raise ValueError("Prior evaluation cost already exceeds the spending limit")
        if not c.dry_run and not c.fixture_mode and not (c.paid_calls_authorized and c.synthetic_processing_authorized):
            raise PermissionError("Live mode requires paid-call and synthetic-processing authorization")
        if not c.dry_run and not c.fixture_mode and not os.getenv("OPENAI_API_KEY"):
            raise PermissionError("Live mode requires a backend OPENAI_API_KEY")
        if c.dry_run and not c.fixture_mode:
            return
        if c.fixture_mode and not c.synthetic_processing_authorized and not c.dry_run:
            raise PermissionError("Fixture processing authorization is missing")

    def report_template(self) -> dict[str, Any]:
        base, all_cases = _fixture_cases(self.fixture_path)
        cases = self._select_cases(all_cases)
        self._guard(cases)
        del base
        return {
            "mode": "dry-run" if self.config.dry_run else ("fixture" if self.config.fixture_mode else "live"),
            "model": self.config.model,
            "evaluation_date": date.today().isoformat(),
            "synthetic_only": True,
            "case_count": len(cases),
            "estimated_max_cost_usd": round(self.config.estimated_max_cost(), 8),
            "estimated_remaining_cost_usd": round(self.config.estimated_max_cost(len(cases)), 8),
            "requests_before": self.config.prior_requests,
            "cases": [{"test_case": case["id"], "expected_behavior": case["expected"],
                       "actual_behavior": None, "citation_results": None,
                       "grounding_assessment": None, "latency_ms": None,
                       "token_usage": None, "estimated_cost_usd": None,
                       "pass": None, "observed_weaknesses": []} for case in cases],
        }

    def run(self) -> dict[str, Any]:
        base, all_cases = _fixture_cases(self.fixture_path)
        cases = self._select_cases(all_cases)
        self._guard(cases)
        report = self.report_template()
        self.last_report = report
        if self.config.dry_run and not self.config.fixture_mode:
            return report
        provider = (self.provider_factory or (lambda: TestProvider() if self.config.fixture_mode
                                               else OpenAIProvider(os.environ["OPENAI_API_KEY"])))()
        total_cost = self.config.prior_cost_usd
        for index, case in enumerate(cases):
            context = _context(case, base)
            started = monotonic()
            try:
                pool = ThreadPoolExecutor(max_workers=1)
                future = pool.submit(provider.analyze, context, case["question"], self.config.model)
                try:
                    result = future.result(timeout=self.config.timeout_seconds)
                finally:
                    pool.shutdown(wait=False, cancel_futures=True)
                if not isinstance(result, ProviderResult):
                    raise ProviderFailure("Provider returned an unexpected result")
                validate_grounding(result.analysis, context)
                metrics = _automated_metrics(result, context, case["expected"])
                usage = {"input_tokens": result.input_tokens, "output_tokens": result.output_tokens,
                         "reasoning_tokens": result.reasoning_tokens}
                rates = MODEL_PRICING[self.config.model]
                cost = ((result.input_tokens or 0) * rates["input"] +
                        (result.output_tokens or 0) * rates["output"]) / 1_000_000
                total_cost += cost
                if total_cost > self.config.spending_limit_usd:
                    raise PermissionError("Spending limit exceeded")
                report["cases"][index].update({"actual_behavior": result.analysis.model_dump(mode="json"),
                    "citation_results": metrics["citation_valid"], "grounding_assessment": metrics,
                    "latency_ms": round((monotonic() - started) * 1000, 2), "token_usage": usage,
                    "estimated_cost_usd": round(cost, 8), "pass": all(metrics.values())})
            except TimeoutError as exc:
                report["status"] = "failed"
                report["failure_category"] = "timeout"
                report["requests_attempted"] = self.config.prior_requests + index + 1
                report["successful_requests"] = self.config.prior_requests + index
                report["actual_cost_usd"] = round(total_cost, 8)
                raise ProviderFailure("Evaluation request timed out", category="timeout") from exc
            except (ProviderFailure, InvalidAnalysis, PermissionError) as exc:
                report["status"] = "failed"
                report["failure_category"] = getattr(exc, "category", "evaluation_failure")
                report["requests_attempted"] = self.config.prior_requests + index + 1
                report["successful_requests"] = self.config.prior_requests + index
                report["actual_cost_usd"] = round(total_cost, 8)
                raise
        report["actual_cost_usd"] = round(total_cost, 8)
        report["run_cost_usd"] = round(total_cost - self.config.prior_cost_usd, 8)
        report["requests_attempted"] = self.config.prior_requests + len(cases)
        report["successful_requests"] = report["requests_attempted"]
        return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Synthetic-only AgriIntel AI evaluation")
    parser.add_argument("--fixture", type=Path, default=Path("tests/fixtures/ai_live_evaluation.json"))
    parser.add_argument("--model", default=os.getenv("AGRIINTEL_AI_MODEL", "gpt-6-luna"))
    parser.add_argument("--max-requests", type=int, default=12)
    parser.add_argument("--max-cost-usd", type=float, default=0.02)
    parser.add_argument("--timeout-seconds", type=float, default=15.0)
    parser.add_argument("--fixture-mode", action="store_true")
    parser.add_argument("--live", action="store_true", help="Required to permit external model calls")
    parser.add_argument("--authorize-paid-calls", action="store_true")
    parser.add_argument("--authorize-synthetic", action="store_true")
    parser.add_argument("--report", type=Path)
    parser.add_argument("--case-id", action="append", default=[])
    parser.add_argument("--exclude-case-id", action="append", default=[])
    parser.add_argument("--prior-requests", type=int, default=0)
    parser.add_argument("--prior-cost-usd", type=float, default=0.0)
    args = parser.parse_args()
    config = EvaluationConfig(model=args.model, max_requests=args.max_requests,
        spending_limit_usd=args.max_cost_usd, timeout_seconds=args.timeout_seconds,
        paid_calls_authorized=args.authorize_paid_calls and os.getenv("AGRIINTEL_AI_PAID_CALLS_APPROVED") == "true",
        synthetic_processing_authorized=args.authorize_synthetic and (
            args.fixture_mode or os.getenv("AGRIINTEL_AI_EXTERNAL_PROCESSING_APPROVED") == "true"),
        dry_run=not args.live, fixture_mode=args.fixture_mode,
        case_ids=tuple(args.case_id), exclude_case_ids=tuple(args.exclude_case_id),
        prior_requests=args.prior_requests, prior_cost_usd=args.prior_cost_usd)
    runner = EvaluationRunner(args.fixture, config)
    try:
        report = runner.run()
    except ProviderFailure as exc:
        report = runner.last_report or runner.report_template()
        report["status"] = "failed"
        report["failure_category"] = exc.category
        rendered = json.dumps(report, indent=2, ensure_ascii=False)
        if args.report:
            args.report.write_text(rendered + "\n", encoding="utf-8")
        print(rendered)
        raise SystemExit(1) from None
    rendered = json.dumps(report, indent=2, ensure_ascii=False)
    if args.report:
        args.report.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
