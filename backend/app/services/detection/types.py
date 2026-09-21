from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class HistoryRow:
    timestamp: datetime
    temperature_c: float | None
    pressure_hpa: float | None
    humidity_pct: float | None


@dataclass
class LayerResult:
    name: str
    fired: bool
    score: float
    anomaly_type: str | None
    evidence: dict[str, Any] = field(default_factory=dict)
    messages: list[str] = field(default_factory=list)

    def as_dict(self) -> dict[str, Any]:
        return {
            "fired": self.fired,
            "score": round(self.score, 4),
            "type": self.anomaly_type,
            "evidence": self.evidence,
            "messages": self.messages,
        }
