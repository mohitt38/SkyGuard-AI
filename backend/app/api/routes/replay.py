from fastapi import APIRouter

from app.schemas.observation import ObservationCreate
from app.schemas.replay import ReplayStartRequest, ReplayStartResponse
from app.services.replay import replay_manager, session_rows

router = APIRouter(prefix="/api/v1/replay", tags=["replay"])


@router.post("/session", response_model=list[ObservationCreate])
def create_browser_session(station_id: str = "AWS_001") -> list[ObservationCreate]:
    """Supply a fresh replay identity. The browser paces ordinary observation requests."""
    return session_rows(None, station_id)


@router.post("/start", response_model=ReplayStartResponse)
async def start_replay(payload: ReplayStartRequest | None = None) -> ReplayStartResponse:
    return await replay_manager.start(payload or ReplayStartRequest())


@router.post("/stop")
async def stop_replay() -> dict[str, str]:
    return await replay_manager.stop()
