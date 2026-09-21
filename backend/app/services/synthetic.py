"""Reproducible synthetic AWS-like series.

Generation formulas are PROJECT DESIGN DECISIONS / heuristics.
They are not climatology and the output is not real AWS or IMD data.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import numpy as np
import pandas as pd

from app.core.config import SkyguardConfig, get_skyguard_config


def _parse_start(value: str) -> datetime:
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=UTC)
    return dt


def generate_clean_frame(cfg: SkyguardConfig | None = None, seed: int | None = None) -> pd.DataFrame:
    cfg = cfg or get_skyguard_config()
    rng = np.random.default_rng(seed if seed is not None else cfg.seed)
    syn = cfg.synthetic
    start = _parse_start(syn.start_utc)
    steps = int((syn.days * 24 * 60) / syn.interval_minutes)
    interval = timedelta(minutes=syn.interval_minutes)

    rows: list[dict[str, object]] = []
    for station_index, station_id in enumerate(syn.stations):
        # Small per-station offsets so two demo stations are not identical.
        temp_offset = station_index * 0.8
        pres_offset = station_index * -1.2
        hum_offset = station_index * 2.0
        pressure_walk = 0.0
        humidity_walk = 0.0
        for step in range(steps):
            ts = start + interval * step
            hour = ts.hour + ts.minute / 60.0
            diurnal = np.sin((hour / 24.0) * 2.0 * np.pi - np.pi / 2.0)
            day_fraction = step / max(steps - 1, 1)
            slow = 0.6 * np.sin(day_fraction * 2.0 * np.pi)

            temperature = (
                syn.temperature.baseline_c
                + temp_offset
                + syn.temperature.diurnal_amplitude_c * diurnal
                + slow
                + float(rng.normal(0.0, syn.temperature.noise_std_c))
            )

            pressure_walk += float(rng.normal(0.0, syn.pressure.walk_std_hpa))
            pressure = (
                syn.pressure.baseline_hpa
                + pres_offset
                + pressure_walk
                + float(rng.normal(0.0, syn.pressure.noise_std_hpa))
            )

            humidity_walk += float(rng.normal(0.0, 0.15))
            humidity = (
                syn.humidity.baseline_pct
                + hum_offset
                + syn.humidity.temp_coupling * (temperature - syn.temperature.baseline_c)
                + humidity_walk
                + float(rng.normal(0.0, syn.humidity.noise_std_pct))
            )
            humidity = float(np.clip(humidity, 15.0, 95.0))

            rows.append(
                {
                    "station_id": station_id,
                    "timestamp": ts.isoformat(),
                    "temperature_c": round(float(temperature), 3),
                    "pressure_hpa": round(float(pressure), 3),
                    "humidity_pct": round(float(humidity), 3),
                    "is_synthetic": True,
                    "source": "skyguard_synthetic_generator",
                }
            )

    frame = pd.DataFrame(rows)
    frame = frame.sort_values(["station_id", "timestamp"]).reset_index(drop=True)
    return frame
