from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException

from app.services.auth import get_current_user_id
from app.services.evaluation import EvaluationService


router = APIRouter(prefix="/evaluation", tags=["evaluation"])
DATASET_PATH = Path(__file__).resolve().parent.parent / "evaluation" / "questions.json"


@router.post("/run")
async def run_evaluation(user_id: str = Depends(get_current_user_id)):
    if not DATASET_PATH.exists():
        raise HTTPException(status_code=500, detail="Evaluation dataset is missing")
    service = EvaluationService()
    return service.run(user_id, service.load_cases(DATASET_PATH))
