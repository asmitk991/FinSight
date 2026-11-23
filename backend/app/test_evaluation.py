from app.services.evaluation import judge_answer


def test_deterministic_judge_checks_numerical_consistency():
    result = judge_answer(
        "You spent INR 1,250.00 this month.",
        "You spent INR 1,250.00 this month.",
        [{"id": "tx-1"}],
        {"debit_total": 1250.0},
    )

    assert result["numerical_consistency"] is True
    assert result["overall"] > 0.5
