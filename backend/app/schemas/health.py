from __future__ import annotations


from pydantic import BaseModel

from app.utils.time import UtcTimestamp


class HealthOut(BaseModel):
    station_id: str
    window_start: UtcTimestamp | None = None
    window_end: UtcTimestamp | None = None
    health_score: float
    anomaly_rate: float
    missing_rate: float
    frozen_event_count: int
    spike_count: int = 0
    observation_count: int = 0
    trend: str
    warning: str | None = None

    model_config = {"from_attributes": True}
