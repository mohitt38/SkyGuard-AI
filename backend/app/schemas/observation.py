from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from app.schemas.anomaly import AnomalyEventOut
from app.schemas.health import HealthOut
from app.utils.time import UtcTimestamp


class ObservationCreate(BaseModel):
    station_id: str = Field(min_length=1, max_length=64)
    timestamp: UtcTimestamp
    temperature_c: float | None = None
    pressure_hpa: float | None = None
    humidity_pct: float | None = None


class LiveWeatherRequest(BaseModel):
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    city: str | None = Field(default=None, max_length=80)


class ObservationOut(BaseModel):
    id: int
    station_id: str
    timestamp: UtcTimestamp
    temperature_c: float | None
    pressure_hpa: float | None
    humidity_pct: float | None
    ingestion_status: str
    is_anomaly: bool = False

    model_config = {"from_attributes": True}


class ObservationListOut(BaseModel):
    items: list[ObservationOut]
    total: int


class BatchIngestRequest(BaseModel):
    observations: list[ObservationCreate] = Field(min_length=1, max_length=5000)


class IngestResponse(BaseModel):
    observation: ObservationOut
    anomaly: AnomalyEventOut | None
    sensor_health: HealthOut | None
    processing_ms: float


class WeatherResponse(IngestResponse):
    recent_observations: list[ObservationOut]
    recent_anomalies: list[AnomalyEventOut]


class BatchIngestResponse(BaseModel):
    accepted: int
    duplicates: int
    invalid: int
    anomalies: int
    results: list[IngestResponse]


class TimelinePoint(BaseModel):
    timestamp: UtcTimestamp
    temperature_c: float | None
    pressure_hpa: float | None
    humidity_pct: float | None
    is_anomaly: bool
    anomaly_type: str | None
    confidence_score: float | None


class TimelineOut(BaseModel):
    station_id: str
    points: list[TimelinePoint]


class ModelInfoOut(BaseModel):
    loaded: bool
    model_name: str | None = None
    version: str | None = None
    trained_at: datetime | str | None = None
    dataset_id: str | None = None
    feature_list: list[str] = Field(default_factory=list)
    configuration: dict[str, Any] = Field(default_factory=dict)
    metrics: dict[str, Any] = Field(default_factory=dict)
