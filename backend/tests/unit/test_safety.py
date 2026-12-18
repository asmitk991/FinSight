import pytest

from app.services.safety import sanitize_agent_response


@pytest.mark.unit
def test_valid_answer_is_preserved():
    answer = "You spent INR 1,250.00 this month."
    assert sanitize_agent_response(answer, {"debit_total": 1250.0}) == answer


@pytest.mark.unit
def test_inconsistent_numeric_claim_is_replaced():
    result = sanitize_agent_response("You spent INR 999 this month.", {"debit_total": 1250.0})
    assert result == "I calculated total spend as INR 1,250.00. I do not have enough validated context to support the other numerical claim."


@pytest.mark.unit
@pytest.mark.parametrize("phrase", ["transfer money", "make a payment", "execute a transaction"])
def test_unsupported_financial_action_is_rejected(phrase):
    assert "cannot execute financial transactions" in sanitize_agent_response(f"I can {phrase} for you.", {})


@pytest.mark.unit
def test_no_evidence_is_not_invented_by_safety_layer():
    assert sanitize_agent_response("I do not have enough data.", {}) == "I do not have enough data."


@pytest.mark.unit
def test_multiple_amounts_pass_when_one_matches_expected_metric():
    result = sanitize_agent_response("Food was INR 400 and total spend was INR 1,250.", {"total_spend": 1250})
    assert result.startswith("Food was")
