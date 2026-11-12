from fastapi import APIRouter, Depends, HTTPException

from app.models.schemas import FinancialGoalCreate, FinancialGoalUpdate
from app.services.auth import get_current_user_id
from app.services.goals import GoalService
from app.services.supabase_store import SupabaseStore


router = APIRouter(prefix="/goals", tags=["goals"])


def service() -> GoalService:
    return GoalService(SupabaseStore())


@router.get("")
async def list_goals(user_id: str = Depends(get_current_user_id)):
    return [service().progress(user_id, goal.id) for goal in service().list(user_id)]


@router.post("")
async def create_goal(payload: FinancialGoalCreate, user_id: str = Depends(get_current_user_id)):
    try:
        return service().create(user_id, payload)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.patch("/{goal_id}")
async def update_goal(goal_id: str, payload: FinancialGoalUpdate, user_id: str = Depends(get_current_user_id)):
    try:
        result = service().update(user_id, goal_id, payload)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    if not result:
        raise HTTPException(status_code=404, detail="Goal not found")
    return result


@router.get("/{goal_id}/progress")
async def get_goal_progress(goal_id: str, user_id: str = Depends(get_current_user_id)):
    result = service().progress(user_id, goal_id)
    if not result:
        raise HTTPException(status_code=404, detail="Goal not found")
    return result


@router.get("/{goal_id}/plan")
async def get_goal_plan(goal_id: str, user_id: str = Depends(get_current_user_id)):
    result = service().plan(user_id, goal_id)
    if not result:
        raise HTTPException(status_code=404, detail="Goal not found")
    return result


@router.post("/recalculate")
async def recalculate_goals(user_id: str = Depends(get_current_user_id)):
    return service().recalculate_auto_tracked(user_id)


@router.delete("/{goal_id}")
async def delete_goal(goal_id: str, user_id: str = Depends(get_current_user_id)):
    if not service().delete(user_id, goal_id):
        raise HTTPException(status_code=404, detail="Goal not found")
    return {"deleted": True}
