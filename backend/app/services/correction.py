"""Suggested / estimated values. Never overwrite raw observations."""

from __future__ import annotations

from dataclasses import dataclass

from app.schemas.observation import ObservationCreate
from app.services.detection.types import HistoryRow
from app.utils.stats import rolling_median


@dataclass
class Correction:
    temperature_c: float | None
    pressure_hpa: float | None
    humidity_pct: float | None
    method: str | None


def _interp(prev: float | None, nxt: float | None, fallback_window: list[float]) -> tuple[float | None, str | None]:
    if prev is not None and nxt is not None:
        return round((prev + nxt) / 2.0, 3), "linear_interpolation"
    median = rolling_median(fallback_window)
    if median is None:
        return None, None
    return round(median, 3), "rolling_median"


def suggest_corrections(
    current: ObservationCreate,
    history: list[HistoryRow],
    future: list[HistoryRow] | None,
    window: int,
) -> Correction:
    future = future or []
    methods: list[str] = []
    values: dict[str, float | None] = {
        "temperature_c": None,
        "pressure_hpa": None,
        "humidity_pct": None,
    }
    for field in values:
        past_vals = [getattr(row, field) for row in history if getattr(row, field) is not None]
        past_vals = [float(v) for v in past_vals][-window:]
        prev = past_vals[-1] if past_vals else None
        nxt = None
        for row in future:
            candidate = getattr(row, field)
            if candidate is not None:
                nxt = float(candidate)
                break
        estimate, method = _interp(prev, nxt, past_vals)
        if estimate is not None and field == "humidity_pct":
            estimate = float(max(0.0, min(100.0, estimate)))
        values[field] = estimate
        if method and estimate is not None:
            methods.append(method)
    if not methods:
        return Correction(None, None, None, None)
    method = "linear_interpolation" if "linear_interpolation" in methods else "rolling_median"
    return Correction(
        temperature_c=values["temperature_c"],
        pressure_hpa=values["pressure_hpa"],
        humidity_pct=values["humidity_pct"],
        method=method,
    )
