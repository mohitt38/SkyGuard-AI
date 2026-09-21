"""Causal feature engineering from temperature, pressure, humidity, and time."""

from __future__ import annotations

import math
from datetime import datetime

import numpy as np
import pandas as pd

from app.services.detection.types import HistoryRow
from app.utils.atmosphere import dew_point_c
from app.utils.stats import rolling_mad, rolling_median

FEATURE_NAMES = [
    "temperature_c",
    "pressure_hpa",
    "humidity_pct",
    "temperature_delta",
    "pressure_delta",
    "humidity_delta",
    "temperature_roll_median",
    "pressure_roll_median",
    "humidity_roll_median",
    "temperature_roll_mad",
    "pressure_roll_mad",
    "humidity_roll_mad",
    "hour_sin",
    "hour_cos",
    "doy_sin",
    "doy_cos",
    "dew_point_c",
    "dew_point_gap_c",
]


def features_from_history(
    timestamp: datetime,
    temperature_c: float | None,
    pressure_hpa: float | None,
    humidity_pct: float | None,
    history: list[HistoryRow],
    window: int = 36,
) -> dict[str, float] | None:
    if temperature_c is None or pressure_hpa is None or humidity_pct is None:
        return None

    def series(name: str) -> list[float]:
        values = [getattr(row, name) for row in history if getattr(row, name) is not None]
        values = [float(v) for v in values][-(window - 1) :]
        values.append(float(getattr_current(name)))
        return values

    def getattr_current(name: str) -> float:
        return {
            "temperature_c": float(temperature_c),
            "pressure_hpa": float(pressure_hpa),
            "humidity_pct": float(humidity_pct),
        }[name]

    t_series = series("temperature_c")
    p_series = series("pressure_hpa")
    h_series = series("humidity_pct")

    t_delta = t_series[-1] - t_series[-2] if len(t_series) >= 2 else 0.0
    p_delta = p_series[-1] - p_series[-2] if len(p_series) >= 2 else 0.0
    h_delta = h_series[-1] - h_series[-2] if len(h_series) >= 2 else 0.0

    hour = timestamp.hour + timestamp.minute / 60.0
    doy = timestamp.timetuple().tm_yday
    td = dew_point_c(float(temperature_c), float(humidity_pct))
    gap = None if td is None else float(temperature_c) - td

    feats = {
        "temperature_c": float(temperature_c),
        "pressure_hpa": float(pressure_hpa),
        "humidity_pct": float(humidity_pct),
        "temperature_delta": float(t_delta),
        "pressure_delta": float(p_delta),
        "humidity_delta": float(h_delta),
        "temperature_roll_median": rolling_median(t_series) or float(temperature_c),
        "pressure_roll_median": rolling_median(p_series) or float(pressure_hpa),
        "humidity_roll_median": rolling_median(h_series) or float(humidity_pct),
        "temperature_roll_mad": rolling_mad(t_series) or 0.0,
        "pressure_roll_mad": rolling_mad(p_series) or 0.0,
        "humidity_roll_mad": rolling_mad(h_series) or 0.0,
        "hour_sin": math.sin(2 * math.pi * hour / 24.0),
        "hour_cos": math.cos(2 * math.pi * hour / 24.0),
        "doy_sin": math.sin(2 * math.pi * doy / 365.0),
        "doy_cos": math.cos(2 * math.pi * doy / 365.0),
        "dew_point_c": 0.0 if td is None else float(td),
        "dew_point_gap_c": 0.0 if gap is None else float(gap),
    }
    return feats


def vectorize(feats: dict[str, float]) -> np.ndarray:
    return np.array([feats[name] for name in FEATURE_NAMES], dtype=float)


def features_for_frame(frame: pd.DataFrame, window: int = 36) -> tuple[np.ndarray, list[int]]:
    """Build a feature matrix in timestamp order per station. Returns X and kept row positions."""
    work = frame.copy()
    work["timestamp"] = pd.to_datetime(work["timestamp"], utc=True)
    work = work.sort_values(["station_id", "timestamp"])
    X_rows: list[np.ndarray] = []
    kept: list[int] = []
    for _station, group in work.groupby("station_id", sort=False):
        history: list[HistoryRow] = []
        for pos, row in group.iterrows():
            ts = row["timestamp"].to_pydatetime()
            t = None if pd.isna(row["temperature_c"]) else float(row["temperature_c"])
            p = None if pd.isna(row["pressure_hpa"]) else float(row["pressure_hpa"])
            h = None if pd.isna(row["humidity_pct"]) else float(row["humidity_pct"])
            feats = features_from_history(ts, t, p, h, history, window=window)
            history.append(HistoryRow(ts, t, p, h))
            if feats is None:
                continue
            X_rows.append(vectorize(feats))
            kept.append(int(pos) if isinstance(pos, (int, np.integer)) else int(row.name))
    if not X_rows:
        return np.empty((0, len(FEATURE_NAMES))), []
    return np.vstack(X_rows), kept
