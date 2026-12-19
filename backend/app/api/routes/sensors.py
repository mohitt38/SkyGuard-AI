from datetime import UTC, datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import db_session
from app.core.exceptions import NotFoundError
from app.db.models import AnomalyEvent, Observation, SensorHealthSnapshot
from app.schemas.health import HealthOut
from app.schemas.observation import TimelineOut, TimelinePoint
from app.services.sensor_health import health_for_station

router = APIRouter(prefix="/api/v1/sensors", tags=["sensors"])


@router.get("", response_model=list[str])
def list_stations(db: Session = Depends(db_session)) -> list[str]:
    query = select(Observation.station_id).group_by(Observation.station_id).order_by(func.max(Observation.id).desc())
    return list(db.scalars(query))


@router.get("/{station_id}/health", response_model=HealthOut | None)
def get_health(station_id: str, db: Session = Depends(db_session), optional: bool = False) -> HealthOut | None:
    snap = db.scalar(
        select(SensorHealthSnapshot)
        .where(SensorHealthSnapshot.station_id == station_id)
        .order_by(SensorHealthSnapshot.created_at.desc())
    )
    if snap is None:
        exists = db.scalar(select(Observation).where(Observation.station_id == station_id).limit(1))
        if exists is None:
            if optional:
                return None
            raise NotFoundError(f"No observations for station {station_id}")
        computed = health_for_station(db, station_id, datetime.now(UTC))
        return HealthOut(
            station_id=computed.station_id,
            window_start=computed.window_start,
            window_end=computed.window_end,
            health_score=computed.health_score,
            anomaly_rate=computed.anomaly_rate,
            missing_rate=computed.missing_rate,
            frozen_event_count=computed.frozen_event_count,
            spike_count=computed.spike_count,
            observation_count=computed.observation_count,
            trend=computed.trend,
            warning=computed.warning,
        )
    return HealthOut(
        station_id=snap.station_id,
        window_start=snap.window_start,
        window_end=snap.window_end,
        health_score=snap.health_score,
        anomaly_rate=snap.anomaly_rate,
        missing_rate=snap.missing_rate,
        frozen_event_count=snap.frozen_event_count,
        spike_count=snap.spike_count,
        observation_count=snap.observation_count,
        trend=snap.trend,
        warning="Possible sensor degradation — inspection recommended."
        if snap.health_score < 75
        else None,
    )


@router.get("/{station_id}/timeline", response_model=TimelineOut)
def get_timeline(
    station_id: str,
    start: datetime | None = None,
    end: datetime | None = None,
    limit: int = Query(default=2000, ge=1, le=8000),
    db: Session = Depends(db_session),
) -> TimelineOut:
    stmt = select(Observation).where(Observation.station_id == station_id)
    if start:
        stmt = stmt.where(Observation.timestamp >= start)
    if end:
        stmt = stmt.where(Observation.timestamp <= end)
    observations = list(db.scalars(stmt.order_by(Observation.timestamp.asc()).limit(limit)).all())
    if not observations:
        raise NotFoundError(f"No observations for station {station_id}")
    events = list(db.scalars(select(AnomalyEvent).where(AnomalyEvent.station_id == station_id)).all())
    by_obs = {event.observation_id: event for event in events}
    points = []
    for obs in observations:
        event = by_obs.get(obs.id)
        points.append(
            TimelinePoint(
                timestamp=obs.timestamp,
                temperature_c=obs.temperature_c,
                pressure_hpa=obs.pressure_hpa,
                humidity_pct=obs.humidity_pct,
                is_anomaly=event is not None,
                anomaly_type=None if event is None else event.anomaly_type,
                confidence_score=None if event is None else event.confidence_score,
            )
        )
    return TimelineOut(station_id=station_id, points=points)
