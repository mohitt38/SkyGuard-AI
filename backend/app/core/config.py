"""Application settings and YAML detection/data configuration."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core.paths import project_root


class TemperatureSynth(BaseModel):
    baseline_c: float = 24.0
    diurnal_amplitude_c: float = 6.0
    noise_std_c: float = 0.25


class PressureSynth(BaseModel):
    baseline_hpa: float = 1012.0
    walk_std_hpa: float = 0.15
    noise_std_hpa: float = 0.08


class HumiditySynth(BaseModel):
    baseline_pct: float = 65.0
    noise_std_pct: float = 1.2
    temp_coupling: float = -1.5


class SyntheticConfig(BaseModel):
    interval_minutes: int = 10
    days: int = 7
    stations: list[str] = Field(default_factory=lambda: ["AWS_001", "AWS_002"])
    start_utc: str = "2026-01-01T00:00:00"
    temperature: TemperatureSynth = Field(default_factory=TemperatureSynth)
    pressure: PressureSynth = Field(default_factory=PressureSynth)
    humidity: HumiditySynth = Field(default_factory=HumiditySynth)


class InjectionConfig(BaseModel):
    anomaly_rate: float = 0.025
    spike_magnitude_temp_c: float = 28.0
    spike_magnitude_pressure_hpa: float = 22.0
    spike_magnitude_humidity_pct: float = 30.0
    frozen_duration_steps: int = 8
    dropout_duration_steps: int = 3
    type_weights: dict[str, float] = Field(
        default_factory=lambda: {
            "SPIKE": 0.35,
            "FROZEN_VALUE": 0.20,
            "COMMUNICATION_ERROR": 0.20,
            "PHYSICAL_INCONSISTENCY": 0.15,
            "MULTIVARIATE_ANOMALY": 0.10,
        }
    )


class EnsembleConfig(BaseModel):
    w_rule: float = 0.30
    w_statistical: float = 0.25
    w_ml: float = 0.30
    w_physical: float = 0.15
    threshold: float = 0.50


class SeverityConfig(BaseModel):
    critical: float = 0.85
    high: float = 0.70
    medium: float = 0.55


class HealthConfig(BaseModel):
    lookback_hours: int = 24
    warning_below: float = 75.0
    trend_delta: float = 0.05


class DetectionConfig(BaseModel):
    frozen_min_steps: int = 6
    frozen_epsilon: float = 1e-6
    humidity_min: float = 0.0
    humidity_max: float = 100.0
    temperature_min_c: float = -20.0
    temperature_max_c: float = 55.0
    pressure_min_hpa: float = 870.0
    pressure_max_hpa: float = 1080.0
    spike_abs_temp_c: float = 8.0
    spike_abs_pressure_hpa: float = 8.0
    spike_abs_humidity_pct: float = 25.0
    spike_robust_z: float = 6.0
    rolling_window: int = 36
    robust_z_threshold: float = 4.0
    dew_point_tolerance_c: float = 0.3
    layer_fire_threshold: float = 0.50
    joint_min_variables: int = 2
    # Isolation Forest may alert on its own only at/above this mapped score.
    # Justified in docs/DATA_AND_ML.md (clean-validation p99 vs this floor).
    ml_independent_min_score: float = 0.70
    ensemble: EnsembleConfig = Field(default_factory=EnsembleConfig)
    severity: SeverityConfig = Field(default_factory=SeverityConfig)
    health: HealthConfig = Field(default_factory=HealthConfig)


class MLConfig(BaseModel):
    n_estimators: int = 100
    contamination: str | float = "auto"
    random_state: int = 42
    train_fraction: float = 0.70
    val_fraction: float = 0.15


class ReplayConfig(BaseModel):
    interval_ms: int = 200
    default_csv: str = "data/sample/aws_sample.csv"


class PathsConfig(BaseModel):
    sample_csv: str = "data/sample/aws_sample.csv"
    clean_csv: str = "data/sample/aws_sample_clean.csv"
    labels_csv: str = "data/sample/aws_sample_labels.csv"
    model_dir: str = "artifacts/models"
    eval_dir: str = "artifacts/evaluation"
    db_path: str = "artifacts/skyguard.sqlite"


class SkyguardConfig(BaseModel):
    seed: int = 42
    synthetic: SyntheticConfig = Field(default_factory=SyntheticConfig)
    injection: InjectionConfig = Field(default_factory=InjectionConfig)
    detection: DetectionConfig = Field(default_factory=DetectionConfig)
    ml: MLConfig = Field(default_factory=MLConfig)
    replay: ReplayConfig = Field(default_factory=ReplayConfig)
    paths: PathsConfig = Field(default_factory=PathsConfig)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="SKYGUARD_",
        env_file=".env",
        extra="ignore",
    )

    app_name: str = "skyguard-ai"
    database_url: str = ""
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    config_path: str = "config/skyguard.yaml"
    host: str = "127.0.0.1"
    port: int = 8000
    data_path: str = ""
    release_dir: str = ""

    def cors_origin_list(self) -> list[str]:
        return [part.strip() for part in self.cors_origins.split(",") if part.strip()]


def _load_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    with path.open(encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}
    if not isinstance(data, dict):
        raise ValueError(f"Config file must be a mapping: {path}")
    return data


@lru_cache
def get_settings() -> Settings:
    return Settings()


@lru_cache
def get_skyguard_config() -> SkyguardConfig:
    settings = get_settings()
    root = project_root()
    path = Path(settings.config_path)
    if not path.is_absolute():
        path = root / path
    return SkyguardConfig.model_validate(_load_yaml(path))


def reload_config() -> SkyguardConfig:
    get_settings.cache_clear()
    get_skyguard_config.cache_clear()
    return get_skyguard_config()


def resolve_path(relative: str) -> Path:
    path = Path(relative)
    if path.is_absolute():
        return path
    return project_root() / path


def database_url() -> str:
    settings = get_settings()
    if settings.database_url:
        return settings.database_url
    cfg = get_skyguard_config()
    db_path = resolve_path(cfg.paths.db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    return f"sqlite:///{db_path.as_posix()}"
