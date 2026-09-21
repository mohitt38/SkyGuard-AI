"""Combine rule, statistical, physical, and ML layers."""

from __future__ import annotations

from dataclasses import dataclass, field
from time import perf_counter
from typing import Any

from app.core.config import DetectionConfig, get_skyguard_config
from app.ml.infer import detect_ml
from app.schemas.enums import AnomalyType, Severity
from app.schemas.observation import ObservationCreate
from app.services.correction import suggest_corrections
from app.services.detection.multivariate import detect_multivariate
from app.services.detection.physical import detect_physical
from app.services.detection.rules import detect_rules
from app.services.detection.seasonal import detect_seasonal
from app.services.detection.spatial import detect_spatial
from app.services.detection.statistical import detect_statistical
from app.services.detection.types import HistoryRow, LayerResult
from app.services.explanation import build_explanation

# Taxonomy, not injection-label lookup. More specific structural faults first.
# Joint deviation is more specific than a univariate spike.
TYPE_PRIORITY = [
    AnomalyType.COMMUNICATION_ERROR,
    AnomalyType.FROZEN_VALUE,
    AnomalyType.PHYSICAL_INCONSISTENCY,
    AnomalyType.RANGE_VIOLATION,
    AnomalyType.SPATIAL_INCONSISTENCY,
    AnomalyType.MULTIVARIATE_ANOMALY,
    AnomalyType.SPIKE,
]


@dataclass
class DetectionResult:
    is_anomaly: bool
    anomaly_type: str | None
    severity: str | None
    confidence_score: float
    explanation: str
    detector_evidence: dict[str, Any]
    suggested_temperature: float | None = None
    suggested_pressure: float | None = None
    suggested_humidity: float | None = None
    correction_method: str | None = None
    processing_ms: float = 0.0
    layers: list[LayerResult] = field(default_factory=list)


def _severity(combined: float, cfg: DetectionConfig) -> str:
    if combined >= cfg.severity.critical:
        return Severity.CRITICAL
    if combined >= cfg.severity.high:
        return Severity.HIGH
    if combined >= cfg.severity.medium:
        return Severity.MEDIUM
    return Severity.LOW


def _pick_type(layers: list[LayerResult]) -> str | None:
    # Isolation Forest always tags MULTIVARIATE_ANOMALY. That must not outrank a
    # specific rule/stat/physical/joint finding (e.g. a univariate spike).
    non_ml = [layer for layer in layers if layer.fired and layer.anomaly_type and layer.name != "ml"]
    candidates = non_ml or [layer for layer in layers if layer.fired and layer.anomaly_type]
    if not candidates:
        return None
    present = {AnomalyType(layer.anomaly_type) for layer in candidates}
    for preferred in TYPE_PRIORITY:
        if preferred in present:
            return preferred
    return candidates[0].anomaly_type


def detect_observation(
    current: ObservationCreate,
    history: list[HistoryRow],
    future: list[HistoryRow] | None = None,
    cfg: DetectionConfig | None = None,
    context: dict[str, Any] | None = None,
) -> DetectionResult:
    started = perf_counter()
    cfg = cfg or get_skyguard_config().detection
    history_sorted = sorted(history, key=lambda row: row.timestamp)
    extra = context or {}
    rule = detect_rules(current, history_sorted, cfg)
    statistical = detect_statistical(current, history_sorted, cfg)
    physical = detect_physical(current, cfg)
    multivariate = detect_multivariate(current, history_sorted, cfg)
    spatial = detect_spatial(current, extra.get("neighbours"), cfg)
    seasonal = detect_seasonal(current, extra.get("hour_medians"), cfg)
    ml = detect_ml(current, history_sorted, cfg.rolling_window, cfg.layer_fire_threshold)
    layers = [rule, statistical, physical, multivariate, spatial, seasonal, ml]

    ens = cfg.ensemble
    combined = (
        ens.w_rule * rule.score
        + ens.w_statistical * statistical.score
        + ens.w_physical * physical.score
        + ens.w_ml * ml.score
    )
    combined = float(max(0.0, min(1.0, combined)))
    specific = (
        rule.fired
        or statistical.fired
        or physical.fired
        or multivariate.fired
        or spatial.fired
        or seasonal.fired
    )
    ml_strong = (
        ml.fired
        and ml.score >= cfg.ml_independent_min_score
        and ml.evidence.get("sklearn_predict") == -1
    )
    # A single layer weight is 0.15–0.30, so a clear rule/stat/physical/joint
    # hit cannot reach 0.50 by weighted sum alone. Isolation Forest predict=-1
    # is not enough by itself unless the mapped score crosses the configured
    # independent floor (ml_independent_min_score).
    is_anomaly = combined >= ens.threshold or specific or ml_strong
    max_layer = max((layer.score for layer in layers if layer.fired), default=0.0)
    confidence_unit = max(combined, max_layer)
    anomaly_type = _pick_type(layers) if is_anomaly else None
    confidence = round(100.0 * confidence_unit, 1)
    explanation = build_explanation(current, layers, is_anomaly, anomaly_type)
    suggested = suggest_corrections(current, history_sorted, future, cfg.rolling_window)

    evidence = {
        "rule": rule.as_dict(),
        "statistical": statistical.as_dict(),
        "physical": physical.as_dict(),
        "multivariate": multivariate.as_dict(),
        "spatial": spatial.as_dict(),
        "seasonal": seasonal.as_dict(),
        "ml": ml.as_dict(),
        "combined_score": round(combined, 4),
        "ml_independent_min_score": cfg.ml_independent_min_score,
        "ml_independent_alert": ml_strong,
        "weights": {
            "rule": ens.w_rule,
            "statistical": ens.w_statistical,
            "physical": ens.w_physical,
            "ml": ens.w_ml,
        },
        "threshold": ens.threshold,
        "note": "Weights are a project design decision and are not claimed optimal.",
    }

    return DetectionResult(
        is_anomaly=is_anomaly,
        anomaly_type=anomaly_type,
        severity=_severity(combined, cfg) if is_anomaly else None,
        confidence_score=confidence,
        explanation=explanation,
        detector_evidence=evidence,
        suggested_temperature=suggested.temperature_c if is_anomaly else None,
        suggested_pressure=suggested.pressure_hpa if is_anomaly else None,
        suggested_humidity=suggested.humidity_pct if is_anomaly else None,
        correction_method=suggested.method if is_anomaly else None,
        processing_ms=(perf_counter() - started) * 1000.0,
        layers=layers,
    )
