from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class AnomalyEventOut(BaseModel):
    id: int
    observation_id: int
    station_id: str
    timestamp: datetime
    anomaly_type: str
    severity: str
    confidence_score: float
    explanation: str
    temperature_c: float | None = None
    pressure_hpa: float | None = None
    humidity_pct: float | None = None
    suggested_temperature: float | None = None
    suggested_pressure: float | None = None
    suggested_humidity: float | None = None
    correction_method: str | None = None
    detector_evidence: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime

    model_config = {"from_attributes": True}


class AnomalyListOut(BaseModel):
    items: list[AnomalyEventOut]
    total: int
