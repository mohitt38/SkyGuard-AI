import json
from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import db_session
from app.core.exceptions import NotFoundError
from app.db.models import AnomalyEvent, Observation
from app.schemas.anomaly import AnomalyEventOut, AnomalyListOut

router = APIRouter(prefix="/api/v1/anomalies", tags=["anomalies"])


def _to_out(event: AnomalyEvent, observation: Observation | None) -> AnomalyEventOut:
    return AnomalyEventOut(
        id=event.id,
        observation_id=event.observation_id,
        station_id=event.station_id,
        timestamp=observation.timestamp if observation else event.created_at,
        anomaly_type=event.anomaly_type,
        severity=event.severity,
        confidence_score=event.confidence_score,
        explanation=event.explanation,
        temperature_c=observation.temperature_c if observation else None,
        pressure_hpa=observation.pressure_hpa if observation else None,
        humidity_pct=observation.humidity_pct if observation else None,
        suggested_temperature=event.suggested_temperature,
        suggested_pressure=event.suggested_pressure,
        suggested_humidity=event.suggested_humidity,
        correction_method=event.correction_method,
        detector_evidence=json.loads(event.detector_evidence or "{}"),
        created_at=event.created_at,
    )


@router.get("", response_model=AnomalyListOut)
def list_anomalies(
    station_id: str | None = None,
    anomaly_type: str | None = None,
    severity: str | None = None,
    start: datetime | None = None,
    end: datetime | None = None,
    min_confidence: float | None = None,
    limit: int = Query(default=200, ge=1, le=2000),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(db_session),
) -> AnomalyListOut:
    stmt = select(AnomalyEvent, Observation).join(
        Observation, Observation.id == AnomalyEvent.observation_id
    )
    count_stmt = select(func.count()).select_from(AnomalyEvent)
    if station_id:
        stmt = stmt.where(AnomalyEvent.station_id == station_id)
        count_stmt = count_stmt.where(AnomalyEvent.station_id == station_id)
    if anomaly_type:
        stmt = stmt.where(AnomalyEvent.anomaly_type == anomaly_type)
        count_stmt = count_stmt.where(AnomalyEvent.anomaly_type == anomaly_type)
    if severity:
        stmt = stmt.where(AnomalyEvent.severity == severity)
        count_stmt = count_stmt.where(AnomalyEvent.severity == severity)
    if min_confidence is not None:
        stmt = stmt.where(AnomalyEvent.confidence_score >= min_confidence)
        count_stmt = count_stmt.where(AnomalyEvent.confidence_score >= min_confidence)
    if start:
        stmt = stmt.where(Observation.timestamp >= start)
    if end:
        stmt = stmt.where(Observation.timestamp <= end)
    total = int(db.scalar(count_stmt) or 0)
    rows = db.execute(
        stmt.order_by(Observation.timestamp.desc()).offset(offset).limit(limit)
    ).all()
    return AnomalyListOut(items=[_to_out(event, obs) for event, obs in rows], total=total)


@router.get("/{anomaly_id}", response_model=AnomalyEventOut)
def get_anomaly(anomaly_id: int, db: Session = Depends(db_session)) -> AnomalyEventOut:
    event = db.get(AnomalyEvent, anomaly_id)
    if event is None:
        raise NotFoundError(f"Anomaly {anomaly_id} not found")
    observation = db.get(Observation, event.observation_id)
    return _to_out(event, observation)
