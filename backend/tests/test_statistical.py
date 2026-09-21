from datetime import timedelta

from app.schemas.enums import AnomalyType
from app.services.detection.statistical import detect_statistical

from tests.helpers import make_obs


def test_statistical_flags_large_deviation(cfg, normal_history, last_ts) -> None:
    current = make_obs(last_ts + timedelta(minutes=10), t=48.0)
    result = detect_statistical(current, normal_history, cfg.detection)
    assert result.fired
    assert result.score >= 0.5


def test_single_variable_statistical_is_spike(cfg, normal_history, last_ts) -> None:
    current = make_obs(last_ts + timedelta(minutes=10), t=48.0)
    result = detect_statistical(current, normal_history, cfg.detection)
    assert result.fired
    assert result.anomaly_type == AnomalyType.SPIKE


def test_joint_statistical_is_multivariate(cfg, normal_history, last_ts) -> None:
    last = normal_history[-1]
    current = make_obs(
        last_ts + timedelta(minutes=10),
        t=(last.temperature_c or 25) + 12.0,
        p=(last.pressure_hpa or 1012) - 12.0,
        h=min(100.0, (last.humidity_pct or 70) + 25.0),
    )
    result = detect_statistical(current, normal_history, cfg.detection)
    assert result.fired
    assert result.anomaly_type == AnomalyType.MULTIVARIATE_ANOMALY


def test_statistical_quiet_on_smooth_series(cfg, normal_history, last_ts) -> None:
    last = normal_history[-1]
    current = make_obs(
        last_ts + timedelta(minutes=10),
        t=(last.temperature_c or 25) + 0.05,
        p=last.pressure_hpa,
        h=last.humidity_pct,
    )
    result = detect_statistical(current, normal_history, cfg.detection)
    assert not result.fired
