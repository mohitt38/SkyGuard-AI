from fastapi import APIRouter

from app.ml.persist import load_model
from app.schemas.observation import ModelInfoOut

router = APIRouter(prefix="/api/v1/model", tags=["model"])


@router.get("/info", response_model=ModelInfoOut)
def model_info() -> ModelInfoOut:
    loaded = load_model()
    if loaded is None:
        return ModelInfoOut(loaded=False)
    meta = loaded.metadata
    return ModelInfoOut(
        loaded=True,
        model_name=meta.get("model_name", "isolation_forest"),
        version=meta.get("version"),
        trained_at=meta.get("saved_at") or meta.get("trained_at"),
        dataset_id=meta.get("dataset_id"),
        feature_list=list(meta.get("feature_list") or []),
        configuration=meta.get("configuration") or {},
        metrics=meta.get("metrics") or {},
    )
