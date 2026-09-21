"""ML feature contribution: SHAP when available, otherwise deviation ranking."""

from __future__ import annotations

from typing import Any

import numpy as np
from sklearn.ensemble import IsolationForest

from app.core.logging import get_logger
from app.ml.features import FEATURE_NAMES

log = get_logger(__name__)


def _shap_contributions(model: IsolationForest, x: np.ndarray) -> list[dict[str, Any]] | None:
    try:
        import shap  # type: ignore
    except Exception:
        return None
    try:
        explainer = shap.TreeExplainer(model)
        values = explainer.shap_values(x.reshape(1, -1))
        if isinstance(values, list):
            values = values[0]
        row = np.asarray(values).reshape(-1)
        return _pack(row)
    except Exception:
        log.warning("SHAP TreeExplainer failed; using deviation ranking", exc_info=True)
        return None


def _deviation_contributions(x: np.ndarray, train_median: np.ndarray | None) -> list[dict[str, Any]]:
    if train_median is None or train_median.shape[0] != x.shape[0]:
        train_median = np.zeros_like(x)
    scale = np.where(np.abs(train_median) < 1e-6, 1.0, np.abs(train_median))
    contrib = (x - train_median) / scale
    return _pack(contrib)


def _pack(values: np.ndarray) -> list[dict[str, Any]]:
    abs_vals = np.abs(values)
    total = float(abs_vals.sum()) or 1.0
    items = []
    for name, raw, abs_v in zip(FEATURE_NAMES, values, abs_vals, strict=False):
        share = float(abs_v) / total
        if share >= 0.18:
            level = "HIGH"
        elif share >= 0.08:
            level = "MEDIUM"
        else:
            level = "LOW"
        items.append(
            {
                "feature": name,
                "contribution": round(float(raw), 5),
                "relative": round(share, 4),
                "level": level,
            }
        )
    items.sort(key=lambda item: abs(item["contribution"]), reverse=True)
    return items


def explain_features(
    model: IsolationForest,
    x: np.ndarray,
    train_median: np.ndarray | None = None,
) -> tuple[list[dict[str, Any]], str]:
    shap_items = _shap_contributions(model, x)
    if shap_items is not None:
        return shap_items, "shap"
    return _deviation_contributions(x, train_median), "deviation_from_train_median"
