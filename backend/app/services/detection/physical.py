"""Layer — physical consistency (RH domain + dew point ≤ temperature)."""

from __future__ import annotations

from app.core.config import DetectionConfig
from app.schemas.enums import AnomalyType
from app.schemas.observation import ObservationCreate
from app.services.detection.types import LayerResult
from app.utils.atmosphere import dew_point_c


def detect_physical(current: ObservationCreate, cfg: DetectionConfig) -> LayerResult:
    messages: list[str] = []
    evidence: dict[str, object] = {}
    score = 0.0
    atype: str | None = None

    if current.humidity_pct is not None:
        if current.humidity_pct < cfg.humidity_min or current.humidity_pct > cfg.humidity_max:
            score = 1.0
            atype = AnomalyType.PHYSICAL_INCONSISTENCY
            messages.append(
                f"Relative humidity {current.humidity_pct:.1f}% is outside the RH% domain "
                f"[{cfg.humidity_min:.0f}, {cfg.humidity_max:.0f}]."
            )
            evidence["humidity_domain"] = "violated"

    if (
        current.temperature_c is not None
        and current.humidity_pct is not None
        and current.humidity_pct > 0
        and current.humidity_pct <= 100
    ):
        td = dew_point_c(current.temperature_c, current.humidity_pct)
        evidence["dew_point_c"] = None if td is None else round(td, 3)
        if td is not None:
            gap = current.temperature_c - td
            evidence["dew_point_gap_c"] = round(gap, 3)
            if td > current.temperature_c + cfg.dew_point_tolerance_c:
                over = td - current.temperature_c
                score = max(score, min(1.0, 0.7 + 0.1 * over))
                atype = AnomalyType.PHYSICAL_INCONSISTENCY
                messages.append(
                    f"Estimated dew point {td:.2f}°C exceeds air temperature "
                    f"{current.temperature_c:.2f}°C by {over:.2f}°C "
                    "(Magnus / Alduchov–Eskridge 1996 approximation)."
                )

    fired = score >= cfg.layer_fire_threshold
    return LayerResult(
        name="physical",
        fired=fired,
        score=min(1.0, score),
        anomaly_type=atype if fired else None,
        evidence=evidence,
        messages=messages,
    )
