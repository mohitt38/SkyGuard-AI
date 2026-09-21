"""Layer 1 — rule-based detection. Thresholds come from config only."""

from __future__ import annotations

from app.core.config import DetectionConfig
from app.schemas.enums import AnomalyType
from app.schemas.observation import ObservationCreate
from app.services.detection.types import HistoryRow, LayerResult
from app.utils.stats import robust_z_score, rolling_mad


def _is_missing(value: float | None) -> bool:
    return value is None


def _same(a: float, b: float, eps: float) -> bool:
    return abs(a - b) <= eps


def detect_rules(
    current: ObservationCreate,
    history: list[HistoryRow],
    cfg: DetectionConfig,
) -> LayerResult:
    messages: list[str] = []
    evidence: dict[str, object] = {}
    best_type: str | None = None
    best_score = 0.0

    missing_fields = [
        name
        for name, value in (
            ("temperature_c", current.temperature_c),
            ("pressure_hpa", current.pressure_hpa),
            ("humidity_pct", current.humidity_pct),
        )
        if _is_missing(value)
    ]
    if missing_fields:
        # Count consecutive missing on the first missing field.
        field = missing_fields[0]
        streak = 1
        for row in reversed(history):
            value = getattr(row, field)
            if value is None:
                streak += 1
            else:
                break
        score = min(1.0, 0.7 + 0.1 * streak)
        messages.append(
            f"{streak} consecutive observation(s) were missing {', '.join(missing_fields)}."
        )
        evidence["missing_fields"] = missing_fields
        evidence["missing_streak"] = streak
        return LayerResult(
            name="rule",
            fired=True,
            score=score,
            anomaly_type=AnomalyType.COMMUNICATION_ERROR,
            evidence=evidence,
            messages=messages,
        )

    # Range / domain checks
    assert current.humidity_pct is not None
    assert current.temperature_c is not None
    assert current.pressure_hpa is not None

    if current.humidity_pct < cfg.humidity_min or current.humidity_pct > cfg.humidity_max:
        messages.append(
            f"Relative humidity {current.humidity_pct:.1f}% is outside the valid RH% domain "
            f"[{cfg.humidity_min:.0f}, {cfg.humidity_max:.0f}]."
        )
        evidence["humidity_pct"] = current.humidity_pct
        best_type = AnomalyType.PHYSICAL_INCONSISTENCY
        best_score = 1.0

    if current.temperature_c < cfg.temperature_min_c or current.temperature_c > cfg.temperature_max_c:
        messages.append(
            f"Temperature {current.temperature_c:.1f}°C is outside the configurable demo "
            f"sanity envelope [{cfg.temperature_min_c:.1f}, {cfg.temperature_max_c:.1f}]°C "
            "(not an official IMD operating range)."
        )
        evidence["temperature_c"] = current.temperature_c
        if best_score < 0.95:
            best_type = AnomalyType.RANGE_VIOLATION
            best_score = max(best_score, 0.95)

    if current.pressure_hpa < cfg.pressure_min_hpa or current.pressure_hpa > cfg.pressure_max_hpa:
        messages.append(
            f"Pressure {current.pressure_hpa:.1f} hPa is outside the configurable demo "
            f"sanity envelope [{cfg.pressure_min_hpa:.1f}, {cfg.pressure_max_hpa:.1f}] hPa "
            "(not an official IMD specification)."
        )
        evidence["pressure_hpa"] = current.pressure_hpa
        if best_score < 0.95:
            best_type = AnomalyType.RANGE_VIOLATION
            best_score = max(best_score, 0.95)

    # Frozen values
    for field, label, unit in (
        ("temperature_c", "Temperature", "°C"),
        ("pressure_hpa", "Pressure", "hPa"),
        ("humidity_pct", "Humidity", "%"),
    ):
        current_value = getattr(current, field)
        streak = 1
        for row in reversed(history):
            prior = getattr(row, field)
            if prior is None or current_value is None:
                break
            if _same(float(prior), float(current_value), cfg.frozen_epsilon):
                streak += 1
            else:
                break
        evidence[f"{field}_repeat"] = streak
        if streak >= cfg.frozen_min_steps:
            score = min(1.0, 0.55 + 0.05 * streak)
            messages.append(
                f"{label} remained unchanged at {current_value}{unit} "
                f"for {streak} consecutive observations."
            )
            if score > best_score:
                best_score = score
                best_type = AnomalyType.FROZEN_VALUE

    # Abrupt change vs previous observation
    spiked_variables: list[str] = []
    if history:
        prev = history[-1]
        checks = (
            ("temperature_c", "Temperature", "°C", cfg.spike_abs_temp_c),
            ("pressure_hpa", "Pressure", "hPa", cfg.spike_abs_pressure_hpa),
            ("humidity_pct", "Humidity", "%", cfg.spike_abs_humidity_pct),
        )
        for field, label, unit, abs_thr in checks:
            cur = getattr(current, field)
            old = getattr(prev, field)
            if cur is None or old is None:
                continue
            delta = float(cur) - float(old)
            evidence[f"{field}_delta"] = round(delta, 4)
            series = [getattr(row, field) for row in history if getattr(row, field) is not None]
            deltas = []
            for i in range(1, len(series)):
                deltas.append(float(series[i]) - float(series[i - 1]))
            z_delta = None
            mad_delta = rolling_mad(deltas) if len(deltas) >= 8 else None
            # If recent deltas are almost constant, MAD≈0 and robust z explodes.
            # Only use z when there is real variability in the delta series.
            if mad_delta is not None and mad_delta > 1e-3:
                z_delta = robust_z_score(delta, deltas)
            if z_delta is not None:
                evidence[f"{field}_delta_robust_z"] = round(z_delta, 3)
            spiked = abs(delta) >= abs_thr or (
                z_delta is not None and abs(z_delta) >= cfg.spike_robust_z
            )
            if spiked:
                spiked_variables.append(field)
                score = min(1.0, abs(delta) / max(abs_thr, 1e-6) * 0.55)
                if z_delta is not None:
                    score = max(score, min(1.0, abs(z_delta) / cfg.spike_robust_z))
                score = max(score, 0.7)
                messages.append(
                    f"{label} changed by {delta:+.2f}{unit} compared with the previous "
                    f"observation interval."
                )
                if score > best_score:
                    best_score = score
                    best_type = AnomalyType.SPIKE

        evidence["spiked_variables"] = spiked_variables
        if len(spiked_variables) >= cfg.joint_min_variables:
            best_type = AnomalyType.MULTIVARIATE_ANOMALY
            best_score = max(best_score, min(1.0, 0.55 + 0.15 * len(spiked_variables)))
            messages.append(
                f"{len(spiked_variables)} variables jumped in the same interval "
                f"({', '.join(spiked_variables)}); treating this as a joint/multivariate "
                "observation rather than a single-variable spike."
            )

    fired = best_score >= cfg.layer_fire_threshold
    return LayerResult(
        name="rule",
        fired=fired,
        score=min(1.0, best_score),
        anomaly_type=best_type if fired else None,
        evidence=evidence,
        messages=messages,
    )
