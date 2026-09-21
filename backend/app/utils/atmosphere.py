"""Defensible atmospheric helpers.

Dew-point approximation: August–Roche–Magnus form with coefficients from
Alduchov, O. A., and R. E. Eskridge, 1996: Improved Magnus form approximation
of saturation vapor pressure. Journal of Applied Meteorology, 35, 601–609.

a = 17.625, b = 243.04 °C
"""

from __future__ import annotations

import math

MAGNUS_A = 17.625
MAGNUS_B = 243.04


def dew_point_c(temperature_c: float, humidity_pct: float) -> float | None:
    """Return dew-point °C, or None if the formula cannot be applied."""
    if humidity_pct <= 0.0 or humidity_pct > 100.0:
        return None
    if not math.isfinite(temperature_c) or not math.isfinite(humidity_pct):
        return None
    if temperature_c <= -MAGNUS_B + 0.1:
        return None
    gamma = math.log(humidity_pct / 100.0) + (MAGNUS_A * temperature_c) / (
        MAGNUS_B + temperature_c
    )
    denom = MAGNUS_A - gamma
    if abs(denom) < 1e-9:
        return None
    return (MAGNUS_B * gamma) / denom
