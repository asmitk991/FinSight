from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Any

from app.models.schemas import AgentToolResult
from app.services.goals import GoalService
from app.services.reporting import aggregate_metrics
from app.services.transaction_store import TransactionRepository
from app.services.supabase_store import SupabaseStore


@dataclass
class FinanceToolRegistry:
    transactions: TransactionRepository
    goals: GoalService

    @classmethod
    def create(cls) -> "FinanceToolRegistry":
        return cls(TransactionRepository(), GoalService(SupabaseStore()))

    def transaction_analysis(
        self,
        user_id: str,
        start_date: date | None = None,
        end_date: date | None = None,
        category: str | None = None,
    ) -> AgentToolResult:
        rows = self.transactions.list_transactions(user_id, start_date=start_date, end_date=end_date, category=category)
        return AgentToolResult(
            tool_name="transaction_analysis",
            data=aggregate_metrics(rows),
            source_transaction_ids=[row.id for row in rows],
        )

    def goal_progress(self, user_id: str, goal_id: str | None = None) -> AgentToolResult:
        goals = self.goals.list(user_id)
        if goal_id:
            goals = [goal for goal in goals if goal.id == goal_id]
        progress = [self.goals.progress(user_id, goal.id).model_dump(mode="json") for goal in goals]
        return AgentToolResult(tool_name="goal_progress", data={"goals": progress})

    def goal_plan(self, user_id: str, goal_id: str) -> AgentToolResult:
        plan = self.goals.plan(user_id, goal_id)
        return AgentToolResult(
            tool_name="goal_plan",
            data=plan.model_dump(mode="json") if plan else {},
            confidence=1.0 if plan else 0.0,
        )
