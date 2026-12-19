from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import db_session
from app.api.routes.anomalies import list_anomalies
from app.api.routes.observations import _broadcast, list_observations
from app.schemas.observation import IngestResponse, LiveWeatherRequest, WeatherResponse
from app.services.live_weather import demonstrate_fault, pull_live_weather

router = APIRouter(prefix="/api/v1/weather", tags=["weather"])


def _finish_weather(db: Session, result: IngestResponse) -> WeatherResponse:
    station = result.observation.station_id
    readings = list_observations(station_id=station, limit=200, offset=0, db=db)
    events = list_anomalies(station_id=station, limit=50, offset=0, db=db)
    db.commit()
    _broadcast(result)
    return WeatherResponse(
        **result.model_dump(), recent_observations=readings.items, recent_anomalies=events.items
    )


@router.post("/live", response_model=WeatherResponse, status_code=201)
def fetch_live_weather(
    payload: LiveWeatherRequest | None = None,
    db: Session = Depends(db_session),
) -> WeatherResponse:
    return _finish_weather(db, pull_live_weather(db, payload))


@router.post("/demo-fault", response_model=WeatherResponse, status_code=201)
def show_sample_fault(db: Session = Depends(db_session)) -> WeatherResponse:
    return _finish_weather(db, demonstrate_fault(db))
