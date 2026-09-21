"""Human-readable explanations built from detector evidence only."""

from __future__ import annotations

from app.schemas.observation import ObservationCreate
from app.services.detection.types import LayerResult


def build_explanation(
    current: ObservationCreate,
    layers: list[LayerResult],
    is_anomaly: bool,
    anomaly_type: str | None,
) -> str:
    if not is_anomaly:
        return (
            f"Observation at {current.timestamp.isoformat()} for {current.station_id} "
            "did not exceed the combined anomaly threshold."
        )
    parts: list[str] = [f"Probable anomaly category: {anomaly_type}."]
    for layer in layers:
        if layer.fired and layer.messages:
            parts.extend(layer.messages)
    fired = [layer.name for layer in layers if layer.fired]
    if fired:
        parts.append("Detectors that fired: " + ", ".join(fired) + ".")
    parts.append(
        f"Raw observation: T={current.temperature_c}, P={current.pressure_hpa}, RH={current.humidity_pct}."
    )
    return " ".join(parts)
