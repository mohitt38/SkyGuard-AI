from fastapi import APIRouter

from app.ml.persist import load_model

router = APIRouter(tags=["health"])


@router.get("/health")
def healthcheck() -> dict:
    loaded = load_model()
    return {
        "status": "ok",
        "service": "skyguard-ai",
        "model_loaded": loaded is not None,
    }
