"""Seeded synthetic anomaly injector.

Output is labelled synthetic data. It is not real meteorological observations.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from app.core.config import SkyguardConfig, get_skyguard_config
from app.schemas.enums import AnomalyType

VARIABLES = ("temperature_c", "pressure_hpa", "humidity_pct")


@dataclass
class InjectionEvent:
    station_id: str
    timestamp: str
    injected_anomaly_type: str
    injected_variable: str
    start_index: int
    duration: int
    original_temperature_c: float | None
    original_pressure_hpa: float | None
    original_humidity_pct: float | None


def _weighted_choice(rng: np.random.Generator, weights: dict[str, float]) -> str:
    keys = list(weights.keys())
    vals = np.array([max(float(weights[k]), 0.0) for k in keys], dtype=float)
    if vals.sum() <= 0:
        return keys[0]
    vals = vals / vals.sum()
    return str(rng.choice(keys, p=vals))


def _force_dewpoint_inconsistency(temp_c: float, humidity_pct: float) -> tuple[float, float]:
    """Create a pair the physical layer can flag.

    With Td derived from T and RH via Magnus, Td > T occurs only when RH > 100%.
    That is a domain violation, not a weather claim. We therefore inject RH=105%.
    """
    _ = humidity_pct
    return float(temp_c), 105.0


def inject_anomalies(
    clean: pd.DataFrame,
    cfg: SkyguardConfig | None = None,
    seed: int | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    cfg = cfg or get_skyguard_config()
    rng = np.random.default_rng(seed if seed is not None else cfg.seed + 17)
    inj = cfg.injection
    out = clean.copy()
    events: list[InjectionEvent] = []

    for station_id, group in out.groupby("station_id", sort=False):
        indexes = list(group.index)
        n = len(indexes)
        if n < 20:
            continue
        n_events = max(1, int(n * inj.anomaly_rate))
        used: set[int] = set()
        attempts = 0
        station_event_count = 0
        while station_event_count < n_events and attempts < n_events * 20:
            attempts += 1
            kind = _weighted_choice(rng, inj.type_weights)
            start_pos = int(rng.integers(8, max(9, n - 12)))
            start_idx = indexes[start_pos]
            if kind == AnomalyType.FROZEN_VALUE:
                planned = int(inj.frozen_duration_steps)
            elif kind == AnomalyType.COMMUNICATION_ERROR:
                planned = int(inj.dropout_duration_steps)
            else:
                planned = 1
            span = [indexes[pos] for pos in range(start_pos, min(n, start_pos + planned))]
            if any(idx in used for idx in span):
                continue

            duration = planned
            variable = str(rng.choice(VARIABLES))
            originals = {
                "temperature_c": out.at[start_idx, "temperature_c"],
                "pressure_hpa": out.at[start_idx, "pressure_hpa"],
                "humidity_pct": out.at[start_idx, "humidity_pct"],
            }

            if kind == AnomalyType.SPIKE:
                magnitude = {
                    "temperature_c": inj.spike_magnitude_temp_c,
                    "pressure_hpa": inj.spike_magnitude_pressure_hpa,
                    "humidity_pct": inj.spike_magnitude_humidity_pct,
                }[variable]
                sign = 1.0 if rng.random() < 0.7 else -1.0
                current = out.at[start_idx, variable]
                if pd.isna(current):
                    continue
                out.at[start_idx, variable] = round(float(current) + sign * magnitude, 3)
                used.add(start_idx)

            elif kind == AnomalyType.FROZEN_VALUE:
                duration = int(inj.frozen_duration_steps)
                hold = out.at[start_idx, variable]
                if pd.isna(hold):
                    continue
                for pos in range(start_pos, min(n, start_pos + duration)):
                    idx = indexes[pos]
                    out.at[idx, variable] = hold
                    used.add(idx)

            elif kind == AnomalyType.COMMUNICATION_ERROR:
                duration = int(inj.dropout_duration_steps)
                garbled = rng.random() < 0.25
                for pos in range(start_pos, min(n, start_pos + duration)):
                    idx = indexes[pos]
                    if garbled and pos == start_pos:
                        # Keep numeric schema; evaluation treats empty as missing.
                        out.at[idx, variable] = np.nan
                    else:
                        out.at[idx, variable] = np.nan
                    used.add(idx)

            elif kind == AnomalyType.PHYSICAL_INCONSISTENCY:
                t = out.at[start_idx, "temperature_c"]
                h = out.at[start_idx, "humidity_pct"]
                if pd.isna(t) or pd.isna(h):
                    continue
                new_t, new_h = _force_dewpoint_inconsistency(float(t), float(h))
                out.at[start_idx, "temperature_c"] = round(new_t, 3)
                out.at[start_idx, "humidity_pct"] = round(new_h, 3)
                variable = "temperature_c,humidity_pct"
                used.add(start_idx)

            elif kind == AnomalyType.MULTIVARIATE_ANOMALY:
                t = out.at[start_idx, "temperature_c"]
                p = out.at[start_idx, "pressure_hpa"]
                h = out.at[start_idx, "humidity_pct"]
                if pd.isna(t) or pd.isna(p) or pd.isna(h):
                    continue
                out.at[start_idx, "temperature_c"] = round(float(t) + 12.0, 3)
                out.at[start_idx, "pressure_hpa"] = round(float(p) - 12.0, 3)
                out.at[start_idx, "humidity_pct"] = round(float(np.clip(h + 25.0, 0.0, 100.0)), 3)
                variable = "temperature_c,pressure_hpa,humidity_pct"
                used.add(start_idx)
            else:
                continue

            event_length = min(duration, n - start_pos)
            events.append(
                InjectionEvent(
                    station_id=str(station_id),
                    timestamp=str(out.at[start_idx, "timestamp"]),
                    injected_anomaly_type=kind,
                    injected_variable=variable,
                    start_index=int(start_idx),
                    duration=event_length,
                    original_temperature_c=_as_opt_float(originals["temperature_c"]),
                    original_pressure_hpa=_as_opt_float(originals["pressure_hpa"]),
                    original_humidity_pct=_as_opt_float(originals["humidity_pct"]),
                )
            )

            # Label every touched row of multi-step events.
            if event_length > 1:
                for pos in range(start_pos + 1, start_pos + event_length):
                    idx = indexes[pos]
                    events.append(
                        InjectionEvent(
                            station_id=str(station_id),
                            timestamp=str(out.at[idx, "timestamp"]),
                            injected_anomaly_type=kind,
                            injected_variable=variable,
                            start_index=int(start_idx),
                            duration=event_length,
                            original_temperature_c=_as_opt_float(out.at[idx, "temperature_c"])
                            if kind != AnomalyType.COMMUNICATION_ERROR
                            else _as_opt_float(clean.at[idx, "temperature_c"])
                            if variable == "temperature_c"
                            else _as_opt_float(out.at[idx, "temperature_c"]),
                            original_pressure_hpa=_as_opt_float(clean.at[idx, "pressure_hpa"])
                            if variable == "pressure_hpa"
                            else _as_opt_float(out.at[idx, "pressure_hpa"]),
                            original_humidity_pct=_as_opt_float(clean.at[idx, "humidity_pct"])
                            if variable == "humidity_pct"
                            else _as_opt_float(out.at[idx, "humidity_pct"]),
                        )
                    )
            station_event_count += 1

    # Restore originals on label rows from the clean frame for correction metrics.
    labels_rows = []
    for event in events:
        clean_match = clean.loc[
            (clean["station_id"] == event.station_id) & (clean["timestamp"] == event.timestamp)
        ]
        orig_t = event.original_temperature_c
        orig_p = event.original_pressure_hpa
        orig_h = event.original_humidity_pct
        if not clean_match.empty:
            row = clean_match.iloc[0]
            orig_t = _as_opt_float(row["temperature_c"])
            orig_p = _as_opt_float(row["pressure_hpa"])
            orig_h = _as_opt_float(row["humidity_pct"])
        # step_in_event is filled after grouping so frozen prefix rows stay labelled
        # as injected but evaluation can mark them not-yet-detectable.
        labels_rows.append(
            {
                "station_id": event.station_id,
                "timestamp": event.timestamp,
                "injected_anomaly_type": event.injected_anomaly_type,
                "injected_variable": event.injected_variable,
                "event_id": f"{event.station_id}:{event.injected_anomaly_type}:{event.start_index}",
                "step_in_event": 0,
                "event_length": event.duration,
                "original_temperature_c": orig_t,
                "original_pressure_hpa": orig_p,
                "original_humidity_pct": orig_h,
                "is_synthetic": True,
            }
        )

    out["is_synthetic"] = True
    out["source"] = "skyguard_synthetic_injector"
    labels = pd.DataFrame(labels_rows)
    if not labels.empty:
        labels = labels.sort_values(["event_id", "timestamp"]).reset_index(drop=True)
        labels = labels.drop_duplicates(subset=["station_id", "timestamp"])
        labels["step_in_event"] = labels.groupby("event_id").cumcount()
        labels["event_length"] = labels.groupby("event_id")["event_id"].transform("count")
    return out, labels


def _as_opt_float(value: object) -> float | None:
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None
