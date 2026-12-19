"""Persist observations and run detection."""

from __future__ import annotations

import json
from datetime import datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import DuplicateObservationError
from app.db.models import AnomalyEvent, Observation
from app.schemas.anomaly import AnomalyEventOut
from app.schemas.enums import IngestionStatus
from app.schemas.health import HealthOut
from app.schemas.observation import IngestResponse, ObservationCreate, ObservationOut
from app.services.detection.ensemble import detect_observation
from app.services.detection.types import HistoryRow
from app.services.sensor_health import health_for_station, persist_health


def _to_history(rows: list[Observation]) -> list[HistoryRow]:
    return [
        HistoryRow(
            timestamp=row.timestamp,
            temperature_c=row.temperature_c,
            pressure_hpa=row.pressure_hpa,
            humidity_pct=row.humidity_pct,
        )
        for row in rows
    ]


def _history_before(db: Session, station_id: str, timestamp: datetime, limit: int = 80) -> list[Observation]:
    stmt = (
        select(Observation)
        .where(Observation.station_id == station_id, Observation.timestamp < timestamp)
        .order_by(Observation.timestamp.desc())
        .limit(limit)
    )
    rows = list(db.scalars(stmt).all())
    rows.reverse()
    return rows


def _history_after(db: Session, station_id: str, timestamp: datetime, limit: int = 5) -> list[Observation]:
    stmt = (
        select(Observation)
        .where(Observation.station_id == station_id, Observation.timestamp > timestamp)
        .order_by(Observation.timestamp.asc())
        .limit(limit)
    )
    return list(db.scalars(stmt).all())


def _anomaly_out(event: AnomalyEvent, observation: Observation) -> AnomalyEventOut:
    return AnomalyEventOut(
        id=event.id,
        observation_id=event.observation_id,
        station_id=event.station_id,
        timestamp=observation.timestamp,
        anomaly_type=event.anomaly_type,
        severity=event.severity,
        confidence_score=event.confidence_score,
        explanation=event.explanation,
        temperature_c=observation.temperature_c,
        pressure_hpa=observation.pressure_hpa,
        humidity_pct=observation.humidity_pct,
        suggested_temperature=event.suggested_temperature,
        suggested_pressure=event.suggested_pressure,
        suggested_humidity=event.suggested_humidity,
        correction_method=event.correction_method,
        detector_evidence=json.loads(event.detector_evidence or "{}"),
        created_at=event.created_at,
    )


def ingest_observation(
    db: Session,
    payload: ObservationCreate,
    *,
    use_future: bool = False,
    context: dict[str, Any] | None = None,
) -> IngestResponse:
    existing = db.scalar(
        select(Observation).where(
            Observation.station_id == payload.station_id,
            Observation.timestamp == payload.timestamp,
        )
    )
    if existing is not None:
        raise DuplicateObservationError(payload.station_id, payload.timestamp.isoformat())

    observation = Observation(
        station_id=payload.station_id,
        timestamp=payload.timestamp,
        temperature_c=payload.temperature_c,
        pressure_hpa=payload.pressure_hpa,
        humidity_pct=payload.humidity_pct,
        ingestion_status=IngestionStatus.OK,
    )
    db.add(observation)
    try:
        db.flush()
    except IntegrityError as exc:
        db.rollback()
        raise DuplicateObservationError(payload.station_id, payload.timestamp.isoformat()) from exc

    past = _history_before(db, payload.station_id, payload.timestamp)
    future_rows = _history_after(db, payload.station_id, payload.timestamp) if use_future else []
    result = detect_observation(
        payload,
        _to_history(past),
        _to_history(future_rows) if use_future else None,
        context=context,
    )

    anomaly_out = None
    if result.is_anomaly and result.anomaly_type:
        event = AnomalyEvent(
            observation_id=observation.id,
            station_id=payload.station_id,
            anomaly_type=result.anomaly_type,
            severity=result.severity or "LOW",
            confidence_score=result.confidence_score,
            explanation=result.explanation,
            suggested_temperature=result.suggested_temperature,
            suggested_pressure=result.suggested_pressure,
            suggested_humidity=result.suggested_humidity,
            correction_method=result.correction_method,
            detector_evidence=json.dumps(result.detector_evidence),
        )
        db.add(event)
        db.flush()
        anomaly_out = _anomaly_out(event, observation)

    computed = health_for_station(db, payload.station_id, payload.timestamp)
    persist_health(db, computed)
    health = HealthOut(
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

    return IngestResponse(
        observation=ObservationOut.model_validate(observation).model_copy(update={"is_anomaly": anomaly_out is not None}),
        anomaly=anomaly_out,
        sensor_health=health,
        processing_ms=round(result.processing_ms, 3),
    )
