from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import db_session
from app.api.routes.observations import _broadcast
from app.schemas.observation import IngestResponse, LiveWeatherRequest
from app.services.live_weather import demonstrate_fault, pull_live_weather

router = APIRouter(prefix="/api/v1/weather", tags=["weather"])


@router.post("/live", response_model=IngestResponse, status_code=201)
def fetch_live_weather(
    payload: LiveWeatherRequest | None = None,
    db: Session = Depends(db_session),
) -> IngestResponse:
    result = pull_live_weather(db, payload)
    _broadcast(result)
    return result


@router.post("/demo-fault", response_model=IngestResponse, status_code=201)
def show_sample_fault(db: Session = Depends(db_session)) -> IngestResponse:
    result = demonstrate_fault(db)
    _broadcast(result)
    return result
