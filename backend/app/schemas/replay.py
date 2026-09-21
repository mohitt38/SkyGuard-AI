from __future__ import annotations

from pydantic import BaseModel, Field


class ReplayStartRequest(BaseModel):
    csv_path: str | None = None
    station_id: str | None = None
    interval_ms: int | None = Field(default=None, ge=20, le=10_000)
    reset_db: bool = False


class ReplayStartResponse(BaseModel):
    status: str
    mode: str = "Simulated Real-Time Stream"
    rows_queued: int = 0
