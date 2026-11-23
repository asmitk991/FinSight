from __future__ import annotations

import argparse
import json
from pathlib import Path

from app.services.evaluation import EvaluationService


def main() -> None:
    parser = argparse.ArgumentParser(description="Run FinSight's deterministic evaluation suite")
    parser.add_argument("--user-id", required=True)
    parser.add_argument("--dataset", default="app/evaluation/questions.json")
    parser.add_argument("--output", default="evaluation-result.json")
    args = parser.parse_args()

    service = EvaluationService()
    result = service.run(args.user_id, service.load_cases(Path(args.dataset)))
    Path(args.output).write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps({key: result[key] for key in ("experiment_id", "case_count", "average_latency_ms", "numerical_pass_rate")}, indent=2))


if __name__ == "__main__":
    main()
