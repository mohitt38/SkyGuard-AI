"""Train Isolation Forest on clean synthetic (or provided) data.

Usage: python -m app.ml.train
"""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
from sklearn.ensemble import IsolationForest

from app.core.config import get_skyguard_config, resolve_path
from app.core.logging import get_logger, setup_logging
from app.ml.features import FEATURE_NAMES, features_for_frame
from app.ml.persist import save_model
from app.services.csv_io import load_observation_frame
from app.services.synthetic import generate_clean_frame

log = get_logger(__name__)


def _temporal_split(n: int, train_frac: float, val_frac: float) -> tuple[slice, slice, slice]:
    n_train = max(1, int(n * train_frac))
    n_val = max(1, int(n * val_frac))
    n_test = max(1, n - n_train - n_val)
    # Rebalance if rounding overflowed.
    if n_train + n_val + n_test > n:
        n_train = n - n_val - n_test
    return slice(0, n_train), slice(n_train, n_train + n_val), slice(n_train + n_val, n)


def train_isolation_forest(clean_csv: Path | None = None) -> dict:
    setup_logging()
    cfg = get_skyguard_config()
    if clean_csv is None:
        clean_csv = resolve_path(cfg.paths.clean_csv)
    if clean_csv.exists():
        frame = load_observation_frame(clean_csv, coerce_numbers=True)
        dataset_id = f"synthetic_clean_file:{clean_csv.name}"
        log.info("Training from %s (%d rows)", clean_csv, len(frame))
    else:
        log.info("Clean CSV missing; generating an in-memory synthetic series")
        frame = generate_clean_frame(cfg, seed=cfg.seed)
        dataset_id = "synthetic_clean_generated_in_memory"

    X, _kept = features_for_frame(frame, window=cfg.detection.rolling_window)
    if len(X) < 30:
        raise RuntimeError("Not enough complete rows to train Isolation Forest")

    tr, va, te = _temporal_split(len(X), cfg.ml.train_fraction, cfg.ml.val_fraction)
    X_train, X_val, X_test = X[tr], X[va], X[te]

    contamination: str | float = cfg.ml.contamination
    model = IsolationForest(
        n_estimators=cfg.ml.n_estimators,
        contamination=contamination,
        random_state=cfg.ml.random_state,
        n_jobs=1,
    )
    model.fit(X_train)

    train_scores = -model.decision_function(X_train)
    val_scores = -model.decision_function(X_val)
    test_scores = -model.decision_function(X_test)
    val_decision = model.decision_function(X_val)
    val_mapped = 1.0 / (1.0 + np.exp(2.0 * val_decision))
    val_mapped_p99 = float(np.percentile(val_mapped, 99))
    independent_floor = cfg.detection.ml_independent_min_score
    measured = {
        "n_train": int(len(X_train)),
        "n_val": int(len(X_val)),
        "n_test": int(len(X_test)),
        "train_score_mean": float(np.mean(train_scores)),
        "val_score_mean": float(np.mean(val_scores)),
        "test_score_mean": float(np.mean(test_scores)),
        "clean_val_mapped_score_p50": float(np.percentile(val_mapped, 50)),
        "clean_val_mapped_score_p99": val_mapped_p99,
        "ml_independent_min_score": independent_floor,
        "note": (
            "Score statistics are on clean temporally later data, not detection accuracy. "
            f"Clean-validation mapped-score p99={val_mapped_p99:.4f}; independent Isolation "
            f"Forest alerts require mapped score >= {independent_floor:.2f} and sklearn predict=-1."
        ),
    }
    if val_mapped_p99 >= independent_floor:
        log.warning(
            "Clean-validation mapped p99 %.4f is at/above ml_independent_min_score %.2f. "
            "Review the floor before claiming Isolation Forest is conservative.",
            val_mapped_p99,
            independent_floor,
        )

    metadata = {
        "model_name": "isolation_forest",
        "version": datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ"),
        "dataset_id": dataset_id,
        "feature_list": FEATURE_NAMES,
        "configuration": {
            "n_estimators": cfg.ml.n_estimators,
            "contamination": contamination,
            "random_state": cfg.ml.random_state,
            "rolling_window": cfg.detection.rolling_window,
            "seed": cfg.seed,
        },
        "metrics": measured,
        "train_median": np.median(X_train, axis=0).tolist(),
        "split": {
            "method": "temporal",
            "train_fraction": cfg.ml.train_fraction,
            "val_fraction": cfg.ml.val_fraction,
        },
    }
    save_model(model, metadata)
    log.info("Training metrics: %s", json.dumps(measured))
    return metadata


def main() -> None:
    train_isolation_forest()


if __name__ == "__main__":
    main()
