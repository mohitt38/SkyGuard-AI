"""Joint / multivariate deviation of temperature, pressure, and humidity.

A univariate spike is one variable jumping. This layer fires only when
`joint_min_variables` (default 2) of the three approved AWS parameters
deviate together from the recent causal baseline.

Deviation evidence (same thresholds as the rule/statistical layers, not
new invented physical laws):

- |delta vs previous interval| >= the configured per-variable spike envelope, or
- |robust z vs the causal rolling window| >= robust_z_threshold

This does not read injection labels.
"""

from __future__ import annotations

from app.core.config import DetectionConfig
from app.schemas.enums import AnomalyType
from app.schemas.observation import ObservationCreate
from app.services.detection.types import HistoryRow, LayerResult
from app.utils.stats import robust_z_score


def detect_multivariate(
    current: ObservationCreate,
    history: list[HistoryRow],
    cfg: DetectionConfig,
) -> LayerResult:
    evidence: dict[str, object] = {}
    messages: list[str] = []
    if (
        current.temperature_c is None
        or current.pressure_hpa is None
        or current.humidity_pct is None
        or not history
    ):
        return LayerResult(
            name="multivariate",
            fired=False,
            score=0.0,
            anomaly_type=None,
            evidence={"ml_status": "skipped_incomplete"},
            messages=[],
        )

    prev = history[-1]
    checks = (
        ("temperature_c", "Temperature", "°C", cfg.spike_abs_temp_c),
        ("pressure_hpa", "Pressure", "hPa", cfg.spike_abs_pressure_hpa),
        ("humidity_pct", "Humidity", "%", cfg.spike_abs_humidity_pct),
    )
    deviant: list[str] = []
    for field, label, unit, abs_thr in checks:
        cur = getattr(current, field)
        old = getattr(prev, field)
        series = [getattr(row, field) for row in history if getattr(row, field) is not None]
        series = [float(v) for v in series][-(cfg.rolling_window - 1) :]
        if cur is not None:
            series.append(float(cur))
        z = robust_z_score(float(cur), series) if cur is not None and len(series) >= 8 else None
        delta = None if cur is None or old is None else float(cur) - float(old)
        delta_flag = delta is not None and abs(delta) >= abs_thr
        z_flag = z is not None and abs(z) >= cfg.robust_z_threshold
        evidence[f"{field}_delta"] = None if delta is None else round(delta, 4)
        evidence[f"{field}_robust_z"] = None if z is None else round(z, 3)
        evidence[f"{field}_joint_flag"] = bool(delta_flag or z_flag)
        if delta_flag or z_flag:
            deviant.append(field)
            bits = []
            if delta is not None:
                bits.append(f"changed by {delta:+.2f}{unit}")
            if z is not None:
                bits.append(f"robust z={z:.2f}")
            messages.append(f"{label} {float(cur):.2f}{unit} is jointly unusual ({'; '.join(bits)}).")

    evidence["deviant_variables"] = deviant
    n = len(deviant)
    if n >= cfg.joint_min_variables:
        score = min(1.0, 0.55 + 0.15 * n)
        messages.insert(
            0,
            f"{n} of 3 meteorological variables deviate together from the recent "
            f"causal baseline (joint minimum {cfg.joint_min_variables}).",
        )
        return LayerResult(
            name="multivariate",
            fired=True,
            score=score,
            anomaly_type=AnomalyType.MULTIVARIATE_ANOMALY,
            evidence=evidence,
            messages=messages,
        )
    return LayerResult(
        name="multivariate",
        fired=False,
        score=0.0,
        anomaly_type=None,
        evidence=evidence,
        messages=[],
    )
