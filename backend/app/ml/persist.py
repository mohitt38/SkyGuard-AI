"""Isolation Forest artifact load/save."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from app.core.config import get_settings, get_skyguard_config, resolve_path
from app.core.logging import get_logger
from app.core.paths import ensure_dir
from app.ml.features import FEATURE_NAMES

log = get_logger(__name__)


@dataclass
class LoadedModel:
    estimator: object
    metadata: dict[str, Any]
    path: Path


_CACHE: LoadedModel | None = None


def model_paths() -> tuple[Path, Path]:
    cfg = get_skyguard_config()
    directory = resolve_path(cfg.paths.model_dir)
    try:
        ensure_dir(directory)
    except OSError:
        pass
    return directory / "isolation_forest.joblib", directory / "metadata.json"


def save_model(estimator: object, metadata: dict[str, Any]) -> tuple[Path, Path]:
    import joblib

    model_path, meta_path = model_paths()
    joblib.dump(estimator, model_path)
    payload = {
        **metadata,
        "feature_list": metadata.get("feature_list", FEATURE_NAMES),
        "saved_at": datetime.now(UTC).isoformat(),
    }
    meta_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    global _CACHE
    _CACHE = LoadedModel(estimator=estimator, metadata=payload, path=model_path)
    log.info("Saved Isolation Forest to %s", model_path)
    return model_path, meta_path


def load_model(force: bool = False) -> LoadedModel | None:
    global _CACHE
    if _CACHE is not None and not force:
        return _CACHE
    release = get_settings().release_dir
    if release:
        directory = resolve_path(release)
        model_path, meta_path = directory / "isolation_forest.joblib", directory / "metadata.json"
    else:
        model_path, meta_path = model_paths()
    if not model_path.exists():
        log.info("No Isolation Forest artifact at %s", model_path)
        _CACHE = None
        return None
    try:
        import joblib
        from sklearn.ensemble import IsolationForest  # noqa: F401
    except ImportError:
        log.info("sklearn/joblib not installed; Isolation Forest skipped")
        _CACHE = None
        return None
    try:
        estimator = joblib.load(model_path)
        metadata = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
        _CACHE = LoadedModel(estimator=estimator, metadata=metadata, path=model_path)
        log.info("Loaded Isolation Forest from %s", model_path)
        return _CACHE
    except Exception:
        log.exception("Failed to load Isolation Forest")
        _CACHE = None
        return None


def clear_model_cache() -> None:
    global _CACHE
    _CACHE = None
