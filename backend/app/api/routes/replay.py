from fastapi import APIRouter

from app.schemas.replay import ReplayStartRequest, ReplayStartResponse
from app.services.replay import replay_manager

router = APIRouter(prefix="/api/v1/replay", tags=["replay"])


@router.post("/start", response_model=ReplayStartResponse)
async def start_replay(payload: ReplayStartRequest | None = None) -> ReplayStartResponse:
    return await replay_manager.start(payload or ReplayStartRequest())


@router.post("/stop")
async def stop_replay() -> dict[str, str]:
    return await replay_manager.stop()
