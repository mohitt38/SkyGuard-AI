from fastapi import APIRouter

from app.core.exceptions import NotFoundError
from app.services.evaluation import load_latest_evaluation

router = APIRouter(prefix="/api/v1/evaluation", tags=["evaluation"])


@router.get("/summary")
def evaluation_summary() -> dict:
    payload = load_latest_evaluation()
    if payload is None:
        raise NotFoundError(
            "No evaluation has been run. From the repo root, with the venv active, "
            "run: python scripts/evaluate.py"
        )
    return payload
