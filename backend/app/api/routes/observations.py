import asyncio
from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import db_session
from app.core.exceptions import DuplicateObservationError, SkyguardError
from app.db.models import AnomalyEvent, Observation
from app.schemas.observation import (
    BatchIngestRequest,
    BatchIngestResponse,
    IngestResponse,
    ObservationCreate,
    ObservationListOut,
    ObservationOut,
)
from app.services.hub import hub
from app.services.ingest import ingest_observation

router = APIRouter(prefix="/api/v1/observations", tags=["observations"])


def _broadcast(result: IngestResponse) -> None:
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            loop.create_task(
                hub.broadcast({"type": "observation", "payload": result.model_dump(mode="json")})
            )
    except RuntimeError:
        return


@router.post("", response_model=IngestResponse, status_code=201)
def create_observation(payload: ObservationCreate, db: Session = Depends(db_session)) -> IngestResponse:
    try:
        result = ingest_observation(db, payload)
    except DuplicateObservationError as exc:
        raise SkyguardError(exc.message, status_code=409) from exc
    db.commit()
    _broadcast(result)
    return result


@router.post("/batch", response_model=BatchIngestResponse)
def create_batch(payload: BatchIngestRequest, db: Session = Depends(db_session)) -> BatchIngestResponse:
    accepted = duplicates = invalid = anomalies = 0
    results: list[IngestResponse] = []
    for item in payload.observations:
        try:
            result = ingest_observation(db, item)
            accepted += 1
            if result.anomaly:
                anomalies += 1
            results.append(result)
            _broadcast(result)
        except DuplicateObservationError:
            duplicates += 1
        except Exception:
            invalid += 1
    return BatchIngestResponse(
        accepted=accepted,
        duplicates=duplicates,
        invalid=invalid,
        anomalies=anomalies,
        results=results,
    )


@router.get("", response_model=ObservationListOut)
def list_observations(
    station_id: str | None = None,
    start: datetime | None = None,
    end: datetime | None = None,
    limit: int = Query(default=500, ge=1, le=5000),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(db_session),
) -> ObservationListOut:
    has_alert = select(AnomalyEvent.id).where(AnomalyEvent.observation_id == Observation.id).exists()
    stmt = select(Observation, has_alert)
    count_stmt = select(func.count()).select_from(Observation)
    if station_id:
        stmt = stmt.where(Observation.station_id == station_id)
        count_stmt = count_stmt.where(Observation.station_id == station_id)
    if start:
        stmt = stmt.where(Observation.timestamp >= start)
        count_stmt = count_stmt.where(Observation.timestamp >= start)
    if end:
        stmt = stmt.where(Observation.timestamp <= end)
        count_stmt = count_stmt.where(Observation.timestamp <= end)
    total = int(db.scalar(count_stmt) or 0)
    rows = db.execute(stmt.order_by(Observation.timestamp.desc()).offset(offset).limit(limit))
    items = [ObservationOut.model_validate(row).model_copy(update={"is_anomaly": flagged}) for row, flagged in rows]
    return ObservationListOut(items=items, total=total)
