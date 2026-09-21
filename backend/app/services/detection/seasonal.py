"""Compare this hour to a short local public-weather baseline. Not a 30-year climate model."""

from __future__ import annotations

from app.core.config import DetectionConfig
from app.schemas.enums import AnomalyType
from app.schemas.observation import ObservationCreate
from app.services.detection.types import LayerResult


def detect_seasonal(
    current: ObservationCreate,
    hour_medians: dict | None,
    cfg: DetectionConfig,
) -> LayerResult:
    typical = None
    sample_n = 0
    if hour_medians and hour_medians.get("temperature_c") is not None:
        typical = float(hour_medians["temperature_c"])
        sample_n = int(hour_medians.get("n") or 0)
    if current.temperature_c is None or typical is None or sample_n < 7:
        return LayerResult(name="seasonal", fired=False, score=0.0, anomaly_type=None)

    delta = abs(float(current.temperature_c) - typical)
    fired = delta >= max(cfg.spike_abs_temp_c, 10.0)
    score = min(1.0, delta / 15.0) if fired else 0.0
    return LayerResult(
        name="seasonal",
        fired=fired,
        score=round(score, 4),
        anomaly_type=AnomalyType.SPIKE if fired else None,
        evidence={
            "hour_median_temp_c": round(typical, 2),
            "sample_n": sample_n,
            "delta_c": round(delta, 2),
            "source": "public hourly baseline for this location, not a multi-year IMD climatology",
        },
        messages=(
            [
                f"Temperature is {delta:.1f}°C from the recent local hourly typical ({typical:.1f}°C, n={sample_n})."
            ]
            if fired
            else []
        ),
    )
