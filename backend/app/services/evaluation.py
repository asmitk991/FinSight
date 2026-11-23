from __future__ import annotations

import json
import re
import time
from pathlib import Path
from uuid import uuid4

from app.models.schemas import EvaluationCase, EvaluationResult, EvaluationScore
from app.config import get_settings
from app.services.agent import FinanceAgentService


class EvaluationService:
    def __init__(self, agent: FinanceAgentService | None = None) -> None:
        self.agent = agent or FinanceAgentService()
        self.results_file = get_settings().data_file.parent / "evaluation_runs.json"

    def load_cases(self, path: Path) -> list[EvaluationCase]:
        return [EvaluationCase.model_validate(row) for row in json.loads(path.read_text())]

    def run(self, user_id: str, cases: list[EvaluationCase], model: str = "deterministic-agent") -> dict:
        experiment_id = str(uuid4())
        results: list[EvaluationResult] = []
        for case in cases:
            started = time.perf_counter()
            response = self.agent.query(
                user_id=user_id,
                question=case.question,
                start_date=case.start_date,
                end_date=case.end_date,
                category=case.expected_category,
            )
            latency_ms = round((time.perf_counter() - started) * 1000, 2)
            actual_total = self._extract_total(response.metrics)
            error = abs(actual_total - case.expected_total) if case.expected_total is not None and actual_total is not None else None
            deterministic = judge_answer(
                case.question,
                response.answer,
                [item.model_dump(mode="json") for item in response.supporting_transactions],
                response.metrics,
            )
            results.append(EvaluationResult(
                case_id=case.id,
                question=case.question,
                answer=response.answer,
                retrieved_transaction_count=len(response.supporting_transactions),
                expected_total=case.expected_total,
                actual_total=actual_total,
                numerical_error=round(error, 2) if error is not None else None,
                numerical_pass=error <= 0.01 if error is not None else None,
                latency_ms=latency_ms,
                model=model,
                experiment_id=experiment_id,
                scores=EvaluationScore(
                    relevance=float(deterministic["relevance"]),
                    groundedness=float(deterministic["groundedness"]),
                    correctness=float(deterministic["numerical_consistency"] is not False),
                    completeness=float(bool(response.metrics)),
                    conciseness=1.0 if len(response.answer) < 500 else 0.5,
                    overall=float(deterministic["overall"]),
                    explanation="Local deterministic evaluation. External LLM judging is intentionally disabled by default for privacy.",
                ),
            ))

        numeric = [item for item in results if item.numerical_pass is not None]
        result = {
            "experiment_id": experiment_id,
            "case_count": len(results),
            "average_latency_ms": round(sum(item.latency_ms for item in results) / len(results), 2) if results else 0,
            "numerical_pass_rate": round(sum(item.numerical_pass for item in numeric) / len(numeric), 3) if numeric else None,
            "results": [item.model_dump(mode="json") for item in results],
        }
        self._persist_local(user_id, result)
        return result

    def _persist_local(self, user_id: str, result: dict) -> None:
        existing = []
        if self.results_file.exists():
            try:
                existing = json.loads(self.results_file.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                existing = []
        existing.append({"user_id": user_id, **result})
        self.results_file.write_text(json.dumps(existing, indent=2), encoding="utf-8")

    @staticmethod
    def _extract_total(metrics: dict) -> float | None:
        for key in ("debit_total", "total_spend", "credit_total"):
            if key in metrics:
                return float(metrics[key])
        return None


def judge_answer(question: str, answer: str, context: list[dict], metrics: dict) -> dict:
    """Deterministic pre-judge used before adding an LLM judge.

    It checks whether the answer includes an amount that agrees with the
    computed metric. Qualitative judge dimensions can be added later without
    changing the evaluation result contract.
    """
    amounts = [float(value.replace(",", "")) for value in re.findall(r"(?:INR|₹)\s*([\d,]+(?:\.\d+)?)", answer)]
    expected = metrics.get("debit_total") or metrics.get("total_spend")
    amount_match = any(abs(value - float(expected)) <= 0.01 for value in amounts) if expected is not None else None
    return {
        "relevance": bool(answer.strip()),
        "groundedness": bool(context) or bool(metrics),
        "numerical_consistency": amount_match,
        "overall": round(sum(bool(value) for value in [bool(answer.strip()), bool(context) or bool(metrics), amount_match is not False]) / 3, 3),
    }
