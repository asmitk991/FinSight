from __future__ import annotations

from datetime import date, datetime

from app.models.schemas import FinancialGoal, FinancialGoalCreate, FinancialGoalUpdate, GoalPlan, GoalProgress, GoalStatus
from app.services.reporting import aggregate_metrics
from app.services.transaction_store import TransactionRepository


class GoalProgressService:
    @staticmethod
    def calculate(goal: FinancialGoal, today: date | None = None) -> GoalProgress:
        today = today or date.today()
        total_days = max((goal.deadline - goal.start_date).days, 1)
        elapsed_days = min(max((today - goal.start_date).days, 0), total_days)
        expected_amount = goal.target_amount * elapsed_days / total_days
        remaining_amount = max(goal.target_amount - goal.current_amount, 0)
        months_remaining = max((goal.deadline - today).days / 30.4375, 1 / 30.4375)
        required_monthly = remaining_amount / months_remaining
        progress_percentage = min(max(goal.current_amount / goal.target_amount * 100, 0), 100)
        variance = goal.current_amount - expected_amount
        is_ahead = variance >= 0
        is_on_track = is_ahead or (remaining_amount <= 0)

        status = goal.status
        if goal.current_amount >= goal.target_amount:
            status = GoalStatus.completed
        elif today > goal.deadline and goal.current_amount < goal.target_amount:
            status = GoalStatus.overdue

        if status != goal.status:
            goal = goal.model_copy(update={"status": status, "updated_at": datetime.utcnow()})

        return GoalProgress(
            goal=goal,
            progress_percentage=round(progress_percentage, 2),
            remaining_amount=round(remaining_amount, 2),
            expected_amount=round(expected_amount, 2),
            variance_amount=round(variance, 2),
            required_monthly_amount=round(required_monthly, 2),
            days_remaining=max((goal.deadline - today).days, 0),
            is_ahead=is_ahead,
            is_on_track=is_on_track,
        )


class GoalService:
    def __init__(self, store) -> None:
        self.store = store

    def list(self, user_id: str) -> list[FinancialGoal]:
        return [FinancialGoal.model_validate(row) for row in self.store.list_goals(user_id)]

    def get(self, user_id: str, goal_id: str) -> FinancialGoal | None:
        row = self.store.get_goal(user_id, goal_id)
        return FinancialGoal.model_validate(row) if row else None

    def create(self, user_id: str, payload: FinancialGoalCreate) -> GoalProgress:
        if payload.deadline <= payload.start_date:
            raise ValueError("deadline must be after start_date")
        goal = FinancialGoal(user_id=user_id, **payload.model_dump())
        saved = self.store.save_goal(goal.model_dump(mode="json"))
        return GoalProgressService.calculate(FinancialGoal.model_validate(saved))

    def update(self, user_id: str, goal_id: str, payload: FinancialGoalUpdate) -> GoalProgress | None:
        current = self.get(user_id, goal_id)
        if not current:
            return None
        updates = payload.model_dump(exclude_unset=True)
        next_goal = current.model_copy(update={**updates, "updated_at": datetime.utcnow()})
        if next_goal.deadline <= next_goal.start_date:
            raise ValueError("deadline must be after start_date")
        saved = self.store.save_goal(next_goal.model_dump(mode="json"))
        return GoalProgressService.calculate(FinancialGoal.model_validate(saved))

    def delete(self, user_id: str, goal_id: str) -> bool:
        return self.store.delete_goal(user_id, goal_id)

    def progress(self, user_id: str, goal_id: str) -> GoalProgress | None:
        goal = self.get(user_id, goal_id)
        return GoalProgressService.calculate(goal) if goal else None

    def plan(self, user_id: str, goal_id: str) -> GoalPlan | None:
        goal = self.get(user_id, goal_id)
        if not goal:
            return None
        progress = GoalProgressService.calculate(goal)
        transactions = TransactionRepository().list_transactions(user_id)
        metrics = aggregate_metrics(transactions)
        categories = metrics.get("category_totals", {})
        discretionary = {
            key: value for key, value in categories.items()
            if key in {"food", "entertainment", "shopping", "other"}
        }
        focus = [key for key, _ in sorted(discretionary.items(), key=lambda item: item[1], reverse=True)[:3]]
        suggested_reduction = min(progress.required_monthly_amount, sum(discretionary.values()) / 3 if discretionary else 0)
        recommendations = [
            f"Target {category} first; it is one of the largest discretionary categories in your history."
            for category in focus
        ]
        if not recommendations:
            recommendations.append("Add more transaction history so the plan can identify realistic reduction opportunities.")
        return GoalPlan(
            goal_id=goal.id,
            summary=(
                f"You need approximately INR {progress.required_monthly_amount:,.2f} per month to reach "
                f"this goal by {goal.deadline.isoformat()}."
            ),
            required_monthly_amount=progress.required_monthly_amount,
            suggested_monthly_reduction=round(suggested_reduction, 2),
            focus_categories=focus,
            recommendations=recommendations,
            supporting_metrics={
                "total_spend": metrics.get("total_spend", 0),
                "category_totals": metrics.get("category_totals", {}),
            },
        )

    def recalculate_auto_tracked(self, user_id: str) -> list[GoalProgress]:
        """Recalculate auto goals from verified cash flow after ingestion."""
        transactions = TransactionRepository().list_transactions(user_id)
        results: list[GoalProgress] = []
        for goal in self.list(user_id):
            if goal.tracking_mode != "auto":
                continue
            relevant = [tx for tx in transactions if tx.date.date() >= goal.start_date]
            received = sum(tx.amount for tx in relevant if tx.type.value == "credit")
            spent = sum(tx.amount for tx in relevant if tx.type.value == "debit")
            current_amount = max(0.0, received - spent)
            updated = goal.model_copy(update={"current_amount": round(current_amount, 2), "updated_at": datetime.utcnow()})
            saved = self.store.save_goal(updated.model_dump(mode="json"))
            results.append(GoalProgressService.calculate(FinancialGoal.model_validate(saved)))
        return results
