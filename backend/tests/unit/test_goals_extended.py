from datetime import date

import pytest
from pydantic import ValidationError

from app.models.schemas import FinancialGoal, FinancialGoalCreate, GoalStatus
from app.services.goals import GoalProgressService


def make_goal(**overrides):
    values = {"user_id": "user-1", "name": "Emergency fund", "target_amount": 60000,
              "current_amount": 24000, "start_date": date(2026, 1, 1), "deadline": date(2026, 7, 1)}
    values.update(overrides)
    return FinancialGoal(**values)


@pytest.mark.unit
def test_goal_at_zero_before_start_has_zero_progress_and_full_remaining():
    progress = GoalProgressService.calculate(make_goal(current_amount=0), today=date(2025, 12, 1))
    assert progress.progress_percentage == 0
    assert progress.remaining_amount == 60000
    assert progress.expected_amount == 0


@pytest.mark.unit
def test_goal_over_target_is_capped_and_completed():
    progress = GoalProgressService.calculate(make_goal(current_amount=70000), today=date(2026, 3, 1))
    assert progress.progress_percentage == 100
    assert progress.remaining_amount == 0
    assert progress.goal.status == GoalStatus.completed
    assert progress.is_on_track is True


@pytest.mark.unit
def test_past_deadline_incomplete_goal_is_overdue():
    progress = GoalProgressService.calculate(make_goal(current_amount=1000), today=date(2027, 1, 1))
    assert progress.goal.status == GoalStatus.overdue
    assert progress.days_remaining == 0
    assert progress.required_monthly_amount > 0


@pytest.mark.unit
def test_invalid_goal_targets_are_rejected_by_schema():
    with pytest.raises(ValidationError):
        FinancialGoalCreate(name="Bad", target_amount=0, start_date=date(2026, 1, 1), deadline=date(2026, 2, 1))
    with pytest.raises(ValidationError):
        FinancialGoalCreate(name="Bad", target_amount=100, current_amount=-1, start_date=date(2026, 1, 1), deadline=date(2026, 2, 1))


@pytest.mark.unit
def test_monthly_contribution_uses_remaining_balance_and_deadline():
    progress = GoalProgressService.calculate(make_goal(target_amount=12000, current_amount=2000, deadline=date(2026, 7, 1)), today=date(2026, 4, 1))
    assert progress.remaining_amount == 10000
    assert progress.required_monthly_amount > 3000
