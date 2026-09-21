from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class EvaluationSummary(BaseModel):
    dataset_id: str
    seed: int
    model_version: str | None = None
    generated_at: str
    injection_config: dict[str, Any] = Field(default_factory=dict)
    metrics: dict[str, Any] = Field(default_factory=dict)
    notes: list[str] = Field(default_factory=list)
