from datetime import date

from app.models.schemas import FinancialGoal, GoalStatus
from app.services.goals import GoalProgressService


def test_goal_progress_is_deterministic():
    goal = FinancialGoal(
        user_id="user-1",
        name="Emergency fund",
        target_amount=60000,
        current_amount=24000,
        start_date=date(2026, 1, 1),
        deadline=date(2026, 6, 30),
    )
    progress = GoalProgressService.calculate(goal, today=date(2026, 4, 1))

    assert progress.progress_percentage == 40.0
    assert progress.remaining_amount == 36000.0
    assert progress.expected_amount > 0
    assert progress.goal.status == GoalStatus.active


def test_completed_goal_is_marked_completed():
    goal = FinancialGoal(
        user_id="user-1",
        name="Trip",
        target_amount=1000,
        current_amount=1000,
        start_date=date(2026, 1, 1),
        deadline=date(2026, 6, 30),
    )
    assert GoalProgressService.calculate(goal, today=date(2026, 2, 1)).goal.status == GoalStatus.completed
