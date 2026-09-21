"""Robust statistics used by the statistical detector and feature engineering."""

from __future__ import annotations

import math

import numpy as np

MAD_TO_SIGMA = 0.6745


def rolling_median(values: list[float] | np.ndarray) -> float | None:
    arr = np.asarray(values, dtype=float)
    arr = arr[np.isfinite(arr)]
    if arr.size == 0:
        return None
    return float(np.median(arr))


def rolling_mad(values: list[float] | np.ndarray) -> float | None:
    arr = np.asarray(values, dtype=float)
    arr = arr[np.isfinite(arr)]
    if arr.size == 0:
        return None
    median = float(np.median(arr))
    return float(np.median(np.abs(arr - median)))


def robust_z_score(value: float, window: list[float] | np.ndarray, eps: float = 1e-9) -> float | None:
    if not math.isfinite(value):
        return None
    median = rolling_median(window)
    mad = rolling_mad(window)
    if median is None or mad is None:
        return None
    return float(MAD_TO_SIGMA * (value - median) / (mad + eps))
