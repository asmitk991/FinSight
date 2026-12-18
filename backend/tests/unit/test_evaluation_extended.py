import pytest

from app.services.evaluation import judge_answer


@pytest.mark.unit
def test_judge_marks_missing_context_as_not_grounded():
    result = judge_answer("What did I spend?", "I cannot tell.", [], {})
    assert result["groundedness"] is False
    assert result["relevance"] is True


@pytest.mark.unit
def test_judge_marks_wrong_total_as_numerically_inconsistent():
    result = judge_answer("What did I spend?", "You spent INR 900.", [{"id": "tx-1"}], {"debit_total": 1000})
    assert result["numerical_consistency"] is False
    assert 0 <= result["overall"] <= 1


@pytest.mark.unit
def test_judge_accepts_evidence_without_a_numeric_metric():
    result = judge_answer("Where?", "At Coffee Day.", [{"id": "tx-1"}], {})
    assert result["numerical_consistency"] is None
    assert result["groundedness"] is True


@pytest.mark.unit
def test_judge_handles_empty_answer_and_empty_context():
    result = judge_answer("Question", "", [], {"debit_total": 10})
    assert result["relevance"] is False
    assert result["groundedness"] is True
    assert 0 <= result["overall"] <= 1
