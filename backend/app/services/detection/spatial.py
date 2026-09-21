"""Compare this station to nearby public-weather points. Not official AWS neighbours."""

from __future__ import annotations

from statistics import median

from app.core.config import DetectionConfig
from app.schemas.enums import AnomalyType
from app.schemas.observation import ObservationCreate
from app.services.detection.types import LayerResult


def detect_spatial(
    current: ObservationCreate,
    neighbours: list[dict] | None,
    cfg: DetectionConfig,
) -> LayerResult:
    usable = [
        row
        for row in neighbours or []
        if isinstance(row, dict) and row.get("temperature_c") is not None
    ]
    if current.temperature_c is None or len(usable) < 2:
        return LayerResult(name="spatial", fired=False, score=0.0, anomaly_type=None)

    neighbour_temps = [float(row["temperature_c"]) for row in usable]
    centre = median(neighbour_temps)
    spread = max(neighbour_temps) - min(neighbour_temps)
    delta = abs(float(current.temperature_c) - centre)
    agreed = spread <= 4.0
    isolated = delta >= cfg.spike_abs_temp_c and agreed
    score = min(1.0, delta / 12.0) if isolated else 0.0
    fired = isolated and score >= cfg.layer_fire_threshold
    return LayerResult(
        name="spatial",
        fired=fired,
        score=round(score, 4),
        anomaly_type=AnomalyType.SPATIAL_INCONSISTENCY if fired else None,
        evidence={
            "neighbour_count": len(usable),
            "neighbour_median_temp_c": round(centre, 2),
            "neighbour_spread_c": round(spread, 2),
            "delta_vs_neighbours_c": round(delta, 2),
            "source": "public city/grid weather, not official AWS neighbours",
        },
        messages=(
            [
                f"This reading is {delta:.1f}°C from nearby points (median {centre:.1f}°C) "
                "while those points agree with each other."
            ]
            if fired
            else []
        ),
    )
