from __future__ import annotations

from enum import StrEnum


class AnomalyType(StrEnum):
    SPIKE = "SPIKE"
    FROZEN_VALUE = "FROZEN_VALUE"
    COMMUNICATION_ERROR = "COMMUNICATION_ERROR"
    RANGE_VIOLATION = "RANGE_VIOLATION"
    PHYSICAL_INCONSISTENCY = "PHYSICAL_INCONSISTENCY"
    MULTIVARIATE_ANOMALY = "MULTIVARIATE_ANOMALY"
    SPATIAL_INCONSISTENCY = "SPATIAL_INCONSISTENCY"


class Severity(StrEnum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class Trend(StrEnum):
    IMPROVING = "improving"
    STABLE = "stable"
    WORSENING = "worsening"


class IngestionStatus(StrEnum):
    OK = "ok"
    INVALID = "invalid"
    DUPLICATE = "duplicate"
