"""Layer 2 — causal rolling median + MAD robust z-score."""

from __future__ import annotations

from app.core.config import DetectionConfig
from app.schemas.enums import AnomalyType
from app.schemas.observation import ObservationCreate
from app.services.detection.types import HistoryRow, LayerResult
from app.utils.stats import robust_z_score, rolling_mad, rolling_median


def detect_statistical(
    current: ObservationCreate,
    history: list[HistoryRow],
    cfg: DetectionConfig,
) -> LayerResult:
    window_n = cfg.rolling_window
    messages: list[str] = []
    evidence: dict[str, object] = {}
    best_score = 0.0
    best_type: str | None = None
    joint_flags = 0

    fields = (
        ("temperature_c", "Temperature", "°C"),
        ("pressure_hpa", "Pressure", "hPa"),
        ("humidity_pct", "Humidity", "%"),
    )

    for field, label, unit in fields:
        cur = getattr(current, field)
        if cur is None:
            continue
        series = [getattr(row, field) for row in history if getattr(row, field) is not None]
        series = series[-(window_n - 1) :]
        series.append(float(cur))
        if len(series) < 8:
            evidence[f"{field}_robust_z"] = None
            continue
        z = robust_z_score(float(cur), series)
        med = rolling_median(series)
        mad = rolling_mad(series)
        evidence[f"{field}_robust_z"] = None if z is None else round(z, 3)
        evidence[f"{field}_roll_median"] = None if med is None else round(med, 3)
        evidence[f"{field}_roll_mad"] = None if mad is None else round(mad, 4)
        if z is None:
            continue
        if abs(z) >= cfg.robust_z_threshold:
            joint_flags += 1
            score = min(1.0, abs(z) / cfg.robust_z_threshold * 0.55)
            score = max(score, 0.6)
            messages.append(
                f"{label} {float(cur):.2f}{unit} has robust z-score {z:.2f} "
                f"versus the last {len(series)} observations "
                f"(threshold {cfg.robust_z_threshold:.1f})."
            )
            if score > best_score:
                best_score = score
                best_type = AnomalyType.SPIKE

    if joint_flags >= cfg.joint_min_variables:
        best_type = AnomalyType.MULTIVARIATE_ANOMALY
        best_score = max(best_score, 0.75)
        messages.append(
            f"{joint_flags} meteorological variables deviate together from their recent "
            "robust baselines (joint / multivariate, not a single-variable spike)."
        )

    fired = best_score >= cfg.layer_fire_threshold
    return LayerResult(
        name="statistical",
        fired=fired,
        score=min(1.0, best_score),
        anomaly_type=best_type if fired else None,
        evidence=evidence,
        messages=messages,
    )
