"""Isolation Forest inference mapped to a 0–1 anomaly score."""

from __future__ import annotations

import math

import numpy as np

from app.ml.explain import explain_features
from app.ml.features import features_from_history, vectorize
from app.ml.persist import load_model
from app.schemas.enums import AnomalyType
from app.schemas.observation import ObservationCreate
from app.services.detection.types import HistoryRow, LayerResult


def _decision_to_score(decision: float) -> float:
    """Monotone map: negative sklearn decision_function => higher anomaly score.

    This is not a calibrated probability.
    """
    return float(1.0 / (1.0 + math.exp(2.0 * decision)))


def detect_ml(
    current: ObservationCreate,
    history: list[HistoryRow],
    window: int,
    fire_threshold: float,
) -> LayerResult:
    loaded = load_model()
    if loaded is None:
        return LayerResult(
            name="ml",
            fired=False,
            score=0.0,
            anomaly_type=None,
            evidence={"ml_status": "unavailable"},
            messages=["Isolation Forest artifact is not loaded; ML layer skipped."],
        )

    feats = features_from_history(
        current.timestamp,
        current.temperature_c,
        current.pressure_hpa,
        current.humidity_pct,
        history,
        window=window,
    )
    if feats is None:
        return LayerResult(
            name="ml",
            fired=False,
            score=0.0,
            anomaly_type=None,
            evidence={"ml_status": "skipped_missing_values"},
            messages=[],
        )

    x = vectorize(feats)
    decision = float(loaded.estimator.decision_function(x.reshape(1, -1))[0])
    predicted = int(loaded.estimator.predict(x.reshape(1, -1))[0])
    score = _decision_to_score(decision)
    train_median = None
    if "train_median" in loaded.metadata:
        train_median = np.asarray(loaded.metadata["train_median"], dtype=float)
    contributions, method = explain_features(loaded.estimator, x, train_median)
    # Fire only when sklearn labels the point an outlier (-1), not when the
    # 0–1 score sits near the uncalibrated 0.5 midpoint of the logistic map.
    fired = predicted == -1 and score >= fire_threshold
    messages = []
    if fired:
        top = ", ".join(
            f"{item['feature']} ({item['level']})" for item in contributions[:3]
        )
        messages.append(
            f"Isolation Forest marked the multivariate observation as unusual "
            f"(anomaly score {score:.2f}; top features: {top})."
        )
    return LayerResult(
        name="ml",
        fired=fired,
        score=score,
        anomaly_type=AnomalyType.MULTIVARIATE_ANOMALY if fired else None,
        evidence={
            "ml_status": "ok",
            "sklearn_predict": predicted,
            "decision_function": round(decision, 5),
            "mapped_score": round(score, 4),
            "explain_method": method,
            "contributions": contributions[:8],
        },
        messages=messages,
    )
