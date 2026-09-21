from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class HealthOut(BaseModel):
    station_id: str
    window_start: datetime | None = None
    window_end: datetime | None = None
    health_score: float
    anomaly_rate: float
    missing_rate: float
    frozen_event_count: int
    spike_count: int = 0
    observation_count: int = 0
    trend: str
    warning: str | None = None

    model_config = {"from_attributes": True}
